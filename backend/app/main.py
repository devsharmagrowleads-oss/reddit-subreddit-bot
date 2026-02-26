from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.endpoints import posts, comments, sources, analytics, settings
from app.core.database import engine, Base

app = FastAPI(
    title="Reddit Subreddit Bot",
    description="Automated subreddit management - posting, commenting, and analytics",
    version="1.0.0",
)

# CORS for frontend dashboard
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(posts.router, prefix="/api")
app.include_router(comments.router, prefix="/api")
app.include_router(sources.router, prefix="/api")
app.include_router(analytics.router, prefix="/api")
app.include_router(settings.router, prefix="/api")


@app.on_event("startup")
async def startup():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


@app.get("/api/health")
async def health_check():
    return {"status": "ok", "service": "reddit-bot"}


@app.get("/api/bot-status")
async def bot_status():
    """Quick status overview for dashboard header."""
    from sqlalchemy import select, func
    from app.core.database import async_session
    from app.models.post import Post, PostStatus
    from app.models.comment import Comment, CommentStatus

    async with async_session() as session:
        posts_pending = (await session.execute(
            select(func.count(Post.id)).where(Post.status == PostStatus.PENDING_REVIEW)
        )).scalar() or 0

        comments_pending = (await session.execute(
            select(func.count(Comment.id)).where(Comment.status == CommentStatus.PENDING_REVIEW)
        )).scalar() or 0

        posts_today = (await session.execute(
            select(func.count(Post.id)).where(Post.status == PostStatus.POSTED)
        )).scalar() or 0

    return {
        "posts_pending_review": posts_pending,
        "comments_pending_review": comments_pending,
        "total_posts_published": posts_today,
    }
