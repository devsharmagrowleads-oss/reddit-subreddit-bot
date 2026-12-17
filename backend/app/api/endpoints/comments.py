from datetime import datetime
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.core.database import get_db
from app.models.comment import Comment, CommentStatus
from app.schemas.comment import CommentCreate, CommentUpdate, CommentResponse, CommentListResponse
from app.services.reddit_service import reddit_service

router = APIRouter(prefix="/comments", tags=["comments"])


@router.get("", response_model=CommentListResponse)
async def list_comments(
    status: Optional[CommentStatus] = None,
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    query = select(Comment)
    count_query = select(func.count(Comment.id))

    if status:
        query = query.where(Comment.status == status)
        count_query = count_query.where(Comment.status == status)

    query = query.order_by(Comment.created_at.desc())
    query = query.offset((page - 1) * per_page).limit(per_page)

    result = await db.execute(query)
    comments = result.scalars().all()

    total_result = await db.execute(count_query)
    total = total_result.scalar()

    return CommentListResponse(
        comments=[CommentResponse.model_validate(c) for c in comments],
        total=total,
    )


@router.post("", response_model=CommentResponse)
async def create_comment(data: CommentCreate, db: AsyncSession = Depends(get_db)):
    comment = Comment(
        body=data.body,
        style=data.style,
        status=CommentStatus.PENDING_REVIEW,
        target_reddit_post_id=data.target_reddit_post_id,
        target_post_title=data.target_post_title,
        target_post_author=data.target_post_author,
        scheduled_at=data.scheduled_at,
    )
    db.add(comment)
    await db.flush()
    await db.refresh(comment)
    return CommentResponse.model_validate(comment)


@router.patch("/{comment_id}", response_model=CommentResponse)
async def update_comment(comment_id: int, data: CommentUpdate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Comment).where(Comment.id == comment_id))
    comment = result.scalar_one_or_none()
    if not comment:
        raise HTTPException(status_code=404, detail="Comment not found")

    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(comment, field, value)

    comment.updated_at = datetime.utcnow()
    await db.flush()
    await db.refresh(comment)
    return CommentResponse.model_validate(comment)


@router.post("/{comment_id}/approve", response_model=CommentResponse)
async def approve_comment(comment_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Comment).where(Comment.id == comment_id))
    comment = result.scalar_one_or_none()
    if not comment:
        raise HTTPException(status_code=404, detail="Comment not found")
    comment.status = CommentStatus.APPROVED
    await db.flush()
    await db.refresh(comment)
    return CommentResponse.model_validate(comment)


@router.post("/{comment_id}/reject", response_model=CommentResponse)
async def reject_comment(comment_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Comment).where(Comment.id == comment_id))
    comment = result.scalar_one_or_none()
    if not comment:
        raise HTTPException(status_code=404, detail="Comment not found")
    comment.status = CommentStatus.REJECTED
    await db.flush()
    await db.refresh(comment)
    return CommentResponse.model_validate(comment)


@router.post("/{comment_id}/publish", response_model=CommentResponse)
async def publish_comment_now(comment_id: int, db: AsyncSession = Depends(get_db)):
    """Manually publish a comment immediately."""
    result = await db.execute(select(Comment).where(Comment.id == comment_id))
    comment = result.scalar_one_or_none()
    if not comment:
        raise HTTPException(status_code=404, detail="Comment not found")
    if comment.status == CommentStatus.POSTED:
        # Submitting again would create a duplicate comment on Reddit.
        raise HTTPException(status_code=409, detail="Comment has already been published")

    reddit_result = reddit_service.submit_comment(
        post_id=comment.target_reddit_post_id,
        body=comment.body,
    )

    if reddit_result["success"]:
        comment.status = CommentStatus.POSTED
        comment.reddit_comment_id = reddit_result["reddit_comment_id"]
        comment.posted_at = datetime.utcnow()
    else:
        comment.status = CommentStatus.FAILED
        # Commit before raising: get_db rolls back on any exception, which
        # would otherwise discard the FAILED status.
        await db.commit()
        raise HTTPException(status_code=500, detail=reddit_result.get("error", "Failed to comment"))

    await db.flush()
    await db.refresh(comment)
    return CommentResponse.model_validate(comment)


@router.delete("/{comment_id}")
async def delete_comment(comment_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Comment).where(Comment.id == comment_id))
    comment = result.scalar_one_or_none()
    if not comment:
        raise HTTPException(status_code=404, detail="Comment not found")
    await db.delete(comment)
    return {"detail": "Comment deleted"}
