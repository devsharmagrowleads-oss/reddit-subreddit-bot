from datetime import datetime
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.core.database import get_db
from app.models.post import Post, PostStatus
from app.schemas.post import PostCreate, PostUpdate, PostResponse, PostListResponse
from app.services.reddit_service import reddit_service

router = APIRouter(prefix="/posts", tags=["posts"])


@router.get("", response_model=PostListResponse)
async def list_posts(
    status: Optional[PostStatus] = None,
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    query = select(Post)
    count_query = select(func.count(Post.id))

    if status:
        query = query.where(Post.status == status)
        count_query = count_query.where(Post.status == status)

    query = query.order_by(Post.created_at.desc())
    query = query.offset((page - 1) * per_page).limit(per_page)

    result = await db.execute(query)
    posts = result.scalars().all()

    total_result = await db.execute(count_query)
    total = total_result.scalar()

    return PostListResponse(
        posts=[PostResponse.model_validate(p) for p in posts],
        total=total,
        page=page,
        per_page=per_page,
    )


@router.get("/{post_id}", response_model=PostResponse)
async def get_post(post_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Post).where(Post.id == post_id))
    post = result.scalar_one_or_none()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    return PostResponse.model_validate(post)


@router.post("", response_model=PostResponse)
async def create_post(data: PostCreate, db: AsyncSession = Depends(get_db)):
    post = Post(
        title=data.title,
        body=data.body,
        url=data.url,
        post_type=data.post_type,
        source_type=data.source_type or "manual",
        status=PostStatus.PENDING_REVIEW,
        scheduled_at=data.scheduled_at,
    )
    db.add(post)
    await db.flush()
    await db.refresh(post)
    return PostResponse.model_validate(post)


@router.patch("/{post_id}", response_model=PostResponse)
async def update_post(post_id: int, data: PostUpdate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Post).where(Post.id == post_id))
    post = result.scalar_one_or_none()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")

    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(post, field, value)

    if data.title or data.body:
        post.edited_by_user = True

    post.updated_at = datetime.utcnow()
    await db.flush()
    await db.refresh(post)
    return PostResponse.model_validate(post)


@router.post("/{post_id}/approve", response_model=PostResponse)
async def approve_post(post_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Post).where(Post.id == post_id))
    post = result.scalar_one_or_none()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    post.status = PostStatus.APPROVED
    post.updated_at = datetime.utcnow()
    await db.flush()
    await db.refresh(post)
    return PostResponse.model_validate(post)


@router.post("/{post_id}/reject", response_model=PostResponse)
async def reject_post(post_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Post).where(Post.id == post_id))
    post = result.scalar_one_or_none()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    post.status = PostStatus.REJECTED
    post.updated_at = datetime.utcnow()
    await db.flush()
    await db.refresh(post)
    return PostResponse.model_validate(post)


@router.post("/{post_id}/publish", response_model=PostResponse)
async def publish_post_now(post_id: int, db: AsyncSession = Depends(get_db)):
    """Manually publish a post immediately."""
    result = await db.execute(select(Post).where(Post.id == post_id))
    post = result.scalar_one_or_none()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    if post.status == PostStatus.POSTED:
        # Submitting again would create a duplicate post on Reddit.
        raise HTTPException(status_code=409, detail="Post has already been published")

    if post.post_type.value == "link" and post.url:
        reddit_result = reddit_service.submit_link_post(post.title, post.url)
    else:
        reddit_result = reddit_service.submit_text_post(post.title, post.body or "")

    if reddit_result["success"]:
        post.status = PostStatus.POSTED
        post.reddit_post_id = reddit_result["reddit_post_id"]
        post.reddit_url = reddit_result["reddit_url"]
        post.posted_at = datetime.utcnow()
    else:
        post.status = PostStatus.FAILED
        post.updated_at = datetime.utcnow()
        # Commit before raising: get_db rolls back on any exception, which
        # would otherwise discard the FAILED status.
        await db.commit()
        raise HTTPException(status_code=500, detail=reddit_result.get("error", "Failed to post"))

    await db.flush()
    await db.refresh(post)
    return PostResponse.model_validate(post)


@router.delete("/{post_id}")
async def delete_post(post_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Post).where(Post.id == post_id))
    post = result.scalar_one_or_none()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    await db.delete(post)
    return {"detail": "Post deleted"}
