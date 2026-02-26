import feedparser
import httpx
import logging
from datetime import datetime
from typing import List, Dict, Any
from bs4 import BeautifulSoup
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.post import Post, PostStatus, PostType
from app.models.content_source import ContentSource, SourceType
from app.services.ai_service import ai_service
from app.services.reddit_service import reddit_service

logger = logging.getLogger(__name__)


class ContentService:
    async def fetch_rss_articles(self, feed_url: str, limit: int = 5) -> List[Dict[str, str]]:
        """Fetch articles from an RSS feed."""
        try:
            feed = feedparser.parse(feed_url)
            articles = []
            for entry in feed.entries[:limit]:
                articles.append({
                    "title": entry.get("title", ""),
                    "summary": entry.get("summary", "")[:500],
                    "url": entry.get("link", ""),
                    "published": entry.get("published", ""),
                })
            return articles
        except Exception as e:
            logger.error(f"Failed to fetch RSS feed {feed_url}: {e}")
            return []

    async def generate_posts_from_sources(self, db: AsyncSession) -> List[Dict[str, Any]]:
        """Generate new post drafts from all active content sources."""
        result = await db.execute(
            select(ContentSource).where(ContentSource.is_active == True)
        )
        sources = result.scalars().all()
        generated_posts = []

        for source in sources:
            try:
                if source.source_type == SourceType.RSS and source.feed_url:
                    articles = await self.fetch_rss_articles(source.feed_url)
                    if articles:
                        posts = ai_service.generate_posts_from_rss(articles)
                        for post_data in posts:
                            post = Post(
                                title=post_data["title"],
                                body=post_data["body"],
                                post_type=PostType.DISCUSSION,
                                status=PostStatus.PENDING_REVIEW,
                                source_type="rss",
                                source_id=source.id,
                                source_url=post_data.get("source_url"),
                            )
                            db.add(post)
                            generated_posts.append(post)

                elif source.source_type == SourceType.TOPIC and source.topic:
                    post_data = ai_service.generate_post(
                        topic=source.topic,
                        post_type="text",
                    )
                    post = Post(
                        title=post_data["title"],
                        body=post_data["body"],
                        post_type=PostType.TEXT,
                        status=PostStatus.PENDING_REVIEW,
                        source_type="topic",
                        source_id=source.id,
                    )
                    db.add(post)
                    generated_posts.append(post)

                elif source.source_type == SourceType.SUBREDDIT_SCRAPE and source.target_subreddit:
                    trending = reddit_service.scrape_subreddit(source.target_subreddit)
                    if trending:
                        posts = ai_service.generate_posts_from_trends(trending)
                        for post_data in posts:
                            post = Post(
                                title=post_data["title"],
                                body=post_data["body"],
                                post_type=PostType.DISCUSSION,
                                status=PostStatus.PENDING_REVIEW,
                                source_type="trending",
                                source_id=source.id,
                            )
                            db.add(post)
                            generated_posts.append(post)

                # Update last fetched time
                source.last_fetched_at = datetime.utcnow()

            except Exception as e:
                logger.error(f"Failed to generate from source {source.id} ({source.name}): {e}")
                continue

        await db.commit()
        logger.info(f"Generated {len(generated_posts)} new post drafts")
        return generated_posts

    async def generate_comments_for_new_posts(self, db: AsyncSession) -> int:
        """Find new posts in subreddit and generate comment replies."""
        from app.models.comment import Comment, CommentStatus, CommentStyle
        from app.core.config import settings as app_settings

        unreplied_posts = reddit_service.get_posts_needing_replies(
            bot_username=app_settings.REDDIT_USERNAME
        )

        count = 0
        for post in unreplied_posts:
            try:
                comment_body = ai_service.generate_comment(
                    post_title=post["title"],
                    post_body=post["body"],
                    post_author=post["author"],
                    style="mixed",
                )
                comment = Comment(
                    body=comment_body,
                    style=CommentStyle.MIXED,
                    status=CommentStatus.PENDING_REVIEW,
                    target_reddit_post_id=post["id"],
                    target_post_title=post["title"],
                    target_post_author=post["author"],
                )
                db.add(comment)
                count += 1
            except Exception as e:
                logger.error(f"Failed to generate comment for post {post['id']}: {e}")
                continue

        await db.commit()
        logger.info(f"Generated {count} comment drafts")
        return count


content_service = ContentService()
