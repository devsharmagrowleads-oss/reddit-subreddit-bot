from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel
from app.models.content_source import SourceType


class SourceCreate(BaseModel):
    name: str
    source_type: SourceType
    feed_url: Optional[str] = None
    topic: Optional[str] = None
    topic_keywords: Optional[List[str]] = None
    target_subreddit: Optional[str] = None
    config: Optional[Dict[str, Any]] = None


class SourceUpdate(BaseModel):
    name: Optional[str] = None
    is_active: Optional[bool] = None
    feed_url: Optional[str] = None
    topic: Optional[str] = None
    topic_keywords: Optional[List[str]] = None
    target_subreddit: Optional[str] = None
    config: Optional[Dict[str, Any]] = None


class SourceResponse(BaseModel):
    id: int
    name: str
    source_type: SourceType
    is_active: bool
    feed_url: Optional[str]
    topic: Optional[str]
    topic_keywords: Optional[List[str]]
    target_subreddit: Optional[str]
    last_fetched_at: Optional[datetime]
    created_at: datetime

    model_config = {"from_attributes": True}
