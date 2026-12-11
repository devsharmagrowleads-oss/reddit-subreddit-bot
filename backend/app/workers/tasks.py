import random
import logging
from datetime import datetime, date, timedelta
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session
from app.workers.celery_app import celery_app
from app.core.config import settings
from app.models.post import Post, PostStatus
from app.models.comment import Comment, CommentStatus
from app.models.analytics import DailyAnalytics
from app.models.content_source import ContentSource, SourceType
from app.models.setting import Setting
from app.services.reddit_service import reddit_service
from app.services.ai_service import ai_service

logger = logging.getLogger(__name__)

# Sync engine for Celery tasks (Celery doesn't support async)
sync_engine = create_engine(settings.DATABASE_URL_SYNC)


def get_setting_value(session: Session, key: str, default: str = "") -> str:
    result = session.execute(select(Setting).where(Setting.key == key))
    setting = result.scalar_one_or_none()
    return setting.value if setting else default


def is_bot_active(session: Session) -> bool:
    return get_setting_value(session, "bot_active", "true") == "true"


def is_within_posting_hours(session: Session) -> bool:
    start = int(get_setting_value(session, "posting_hours_start", "8"))
    end = int(get_setting_value(session, "posting_hours_end", "22"))
    current_hour = datetime.utcnow().hour
    return start <= current_hour < end


@celery_app.task(name="app.workers.tasks.generate_content_task")
def generate_content_task():
    """Generate new post drafts from all active content sources."""
    with Session(sync_engine) as session:
        if not is_bot_active(session):
            logger.info("Bot is inactive, skipping content generation")
            return

        sources = session.execute(
            select(ContentSource).where(ContentSource.is_active == True)
        ).scalars().all()

        generated = 0
        for source in sources:
            try:
                if source.source_type == SourceType.TOPIC and source.topic:
                    post_data = ai_service.generate_post(topic=source.topic)
                    post = Post(
                        title=post_data["title"],
                        body=post_data["body"],
                        status=PostStatus.PENDING_REVIEW,
                        source_type="topic",
                        source_id=source.id,
                    )
                    session.add(post)
                    generated += 1

                elif source.source_type == SourceType.SUBREDDIT_SCRAPE and source.target_subreddit:
                    trending = reddit_service.scrape_subreddit(source.target_subreddit)
                    if trending:
                        posts = ai_service.generate_posts_from_trends(trending)
                        for pd in posts:
                            post = Post(
                                title=pd["title"],
                                body=pd["body"],
                                status=PostStatus.PENDING_REVIEW,
                                source_type="trending",
                                source_id=source.id,
                            )
                            session.add(post)
                            generated += 1

                source.last_fetched_at = datetime.utcnow()
            except Exception as e:
                logger.error(f"Failed to generate from source {source.id}: {e}")

        session.commit()
        logger.info(f"Generated {generated} new post drafts")
        return {"generated": generated}


@celery_app.task(name="app.workers.tasks.publish_scheduled_posts_task")
def publish_scheduled_posts_task():
    """Publish approved posts that are due."""
    with Session(sync_engine) as session:
        if not is_bot_active(session) or not is_within_posting_hours(session):
            return

        # Get posts per day limit
        max_daily = int(get_setting_value(session, "posts_per_day", "4"))

        # Check how many already posted today
        today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
        posted_today = session.execute(
            select(Post).where(
                Post.status == PostStatus.POSTED,
                Post.posted_at >= today_start,
            )
        ).scalars().all()

        remaining = max_daily - len(posted_today)
        if remaining <= 0:
            logger.info("Daily post limit reached")
            return

        # Get approved posts
        approved = session.execute(
            select(Post).where(Post.status == PostStatus.APPROVED).order_by(Post.created_at)
        ).scalars().all()

        published = 0
        for post in approved[:remaining]:
            try:
                if post.url:
                    result = reddit_service.submit_link_post(post.title, post.url)
                else:
                    result = reddit_service.submit_text_post(post.title, post.body or "")

                if result["success"]:
                    post.status = PostStatus.POSTED
                    post.reddit_post_id = result["reddit_post_id"]
                    post.reddit_url = result["reddit_url"]
                    post.posted_at = datetime.utcnow()
                    published += 1
                else:
                    post.status = PostStatus.FAILED
                    logger.error(f"Failed to publish post {post.id}: {result.get('error')}")
            except Exception as e:
                post.status = PostStatus.FAILED
                logger.error(f"Error publishing post {post.id}: {e}")

        session.commit()
        logger.info(f"Published {published} posts")
        return {"published": published}


@celery_app.task(name="app.workers.tasks.scan_and_generate_comments_task")
def scan_and_generate_comments_task():
    """Scan for new member posts and generate comment drafts."""
    with Session(sync_engine) as session:
        if not is_bot_active(session):
            return

        auto_approve = get_setting_value(session, "auto_approve_comments", "false") == "true"
        style = get_setting_value(session, "comment_style", "mixed")
        min_delay = int(get_setting_value(session, "min_comment_delay_minutes", "5"))
        max_delay = int(get_setting_value(session, "max_comment_delay_minutes", "30"))

        unreplied = reddit_service.get_posts_needing_replies(settings.REDDIT_USERNAME)

        generated = 0
        for post in unreplied:
            try:
                body = ai_service.generate_comment(
                    post_title=post["title"],
                    post_body=post["body"],
                    post_author=post["author"],
                    style=style,
                )
                comment = Comment(
                    body=body,
                    status=CommentStatus.APPROVED if auto_approve else CommentStatus.PENDING_REVIEW,
                    target_reddit_post_id=post["id"],
                    target_post_title=post["title"],
                    target_post_author=post["author"],
                    scheduled_at=datetime.utcnow() + timedelta(minutes=random.randint(min_delay, max_delay)),
                )
                session.add(comment)
                generated += 1
            except Exception as e:
                logger.error(f"Failed to generate comment for post {post['id']}: {e}")

        session.commit()
        logger.info(f"Generated {generated} comment drafts")
        return {"generated": generated}


@celery_app.task(name="app.workers.tasks.publish_approved_comments_task")
def publish_approved_comments_task():
    """Publish approved comments with randomized delays."""
    with Session(sync_engine) as session:
        if not is_bot_active(session):
            return

        now = datetime.utcnow()
        approved = session.execute(
            select(Comment).where(
                Comment.status == CommentStatus.APPROVED,
                (Comment.scheduled_at.is_(None)) | (Comment.scheduled_at <= now),
            ).order_by(Comment.created_at)
        ).scalars().all()

        published = 0
        for comment in approved:
            try:
                result = reddit_service.submit_comment(
                    post_id=comment.target_reddit_post_id,
                    body=comment.body,
                )
                if result["success"]:
                    comment.status = CommentStatus.POSTED
                    comment.reddit_comment_id = result["reddit_comment_id"]
                    comment.posted_at = datetime.utcnow()
                    published += 1
                else:
                    comment.status = CommentStatus.FAILED
            except Exception as e:
                comment.status = CommentStatus.FAILED
                logger.error(f"Error publishing comment {comment.id}: {e}")

        session.commit()
        logger.info(f"Published {published} comments")
        return {"published": published}


@celery_app.task(name="app.workers.tasks.update_analytics_task")
def update_analytics_task():
    """Update daily analytics snapshot."""
    with Session(sync_engine) as session:
        today = date.today()

        # Get or create today's analytics entry
        result = session.execute(select(DailyAnalytics).where(DailyAnalytics.date == today))
        analytics = result.scalar_one_or_none()
        if not analytics:
            analytics = DailyAnalytics(date=today)
            session.add(analytics)

        today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)

        # Count today's posts
        posts_published = session.execute(
            select(Post).where(Post.posted_at >= today_start, Post.status == PostStatus.POSTED)
        ).scalars().all()
        analytics.posts_published = len(posts_published)

        # Count today's comments
        comments_published = session.execute(
            select(Comment).where(Comment.posted_at >= today_start, Comment.status == CommentStatus.POSTED)
        ).scalars().all()
        analytics.comments_published = len(comments_published)

        # Get subreddit stats
        try:
            stats = reddit_service.get_subreddit_stats()
            analytics.subscriber_count = stats.get("subscribers", 0)
            analytics.active_users = stats.get("active_users", 0)
        except Exception:
            pass

        session.commit()
        logger.info(f"Updated analytics for {today}")
