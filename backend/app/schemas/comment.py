from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel
from app.models.comment import CommentStatus, CommentStyle


class CommentCreate(BaseModel):
    body: str
    style: CommentStyle = CommentStyle.MIXED
    target_reddit_post_id: str
    target_post_title: Optional[str] = None
    target_post_author: Optional[str] = None
    scheduled_at: Optional[datetime] = None


class CommentUpdate(BaseModel):
    body: Optional[str] = None
    style: Optional[CommentStyle] = None
    status: Optional[CommentStatus] = None
    scheduled_at: Optional[datetime] = None


class CommentResponse(BaseModel):
    id: int
    body: str
    style: CommentStyle
    status: CommentStatus
    target_reddit_post_id: str
    target_post_title: Optional[str]
    target_post_author: Optional[str]
    reddit_comment_id: Optional[str]
    upvotes: int
    scheduled_at: Optional[datetime]
    posted_at: Optional[datetime]
    created_at: datetime

    model_config = {"from_attributes": True}


class CommentListResponse(BaseModel):
    comments: List[CommentResponse]
    total: int
