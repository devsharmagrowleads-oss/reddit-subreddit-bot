from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel
from app.models.post import PostStatus, PostType


class PostCreate(BaseModel):
    title: str
    body: Optional[str] = None
    url: Optional[str] = None
    post_type: PostType = PostType.TEXT
    source_type: Optional[str] = None
    scheduled_at: Optional[datetime] = None


class PostUpdate(BaseModel):
    title: Optional[str] = None
    body: Optional[str] = None
    url: Optional[str] = None
    post_type: Optional[PostType] = None
    status: Optional[PostStatus] = None
    scheduled_at: Optional[datetime] = None


class PostResponse(BaseModel):
    id: int
    title: str
    body: Optional[str]
    url: Optional[str]
    post_type: PostType
    status: PostStatus
    source_type: Optional[str]
    reddit_post_id: Optional[str]
    reddit_url: Optional[str]
    upvotes: int
    num_comments: int
    scheduled_at: Optional[datetime]
    posted_at: Optional[datetime]
    edited_by_user: bool
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class PostListResponse(BaseModel):
    posts: List[PostResponse]
    total: int
    page: int
    per_page: int
