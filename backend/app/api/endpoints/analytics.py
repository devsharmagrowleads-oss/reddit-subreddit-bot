from datetime import date, timedelta
from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.core.database import get_db
from app.models.analytics import DailyAnalytics
from app.models.post import Post, PostStatus
from app.models.comment import Comment, CommentStatus
from app.schemas.analytics import AnalyticsResponse, AnalyticsSummary
from app.services.reddit_service import reddit_service

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/summary", response_model=AnalyticsSummary)
async def get_summary(
    days: int = Query(30, ge=1, le=365),
    db: AsyncSession = Depends(get_db),
):
    since = date.today() - timedelta(days=days)

    # Get daily stats
    result = await db.execute(
        select(DailyAnalytics)
        .where(DailyAnalytics.date >= since)
        .order_by(DailyAnalytics.date.desc())
    )
    daily_stats = result.scalars().all()

    # Get totals
    posts_result = await db.execute(
        select(func.count(Post.id)).where(Post.status == PostStatus.POSTED)
    )
    total_posts = posts_result.scalar() or 0

    comments_result = await db.execute(
        select(func.count(Comment.id)).where(Comment.status == CommentStatus.POSTED)
    )
    total_comments = comments_result.scalar() or 0

    upvotes_result = await db.execute(select(func.sum(Post.upvotes)))
    total_upvotes = upvotes_result.scalar() or 0

    # Get subscriber count from Reddit
    try:
        stats = reddit_service.get_subreddit_stats()
        subscriber_count = stats.get("subscribers", 0)
    except Exception:
        subscriber_count = daily_stats[0].subscriber_count if daily_stats else 0

    return AnalyticsSummary(
        total_posts=total_posts,
        total_comments=total_comments,
        total_upvotes=total_upvotes,
        subscriber_count=subscriber_count,
        daily_stats=[AnalyticsResponse.model_validate(s) for s in daily_stats],
    )


@router.get("/subreddit")
async def get_subreddit_stats():
    """Get live subreddit stats from Reddit."""
    try:
        return reddit_service.get_subreddit_stats()
    except Exception as e:
        return {"error": str(e)}
