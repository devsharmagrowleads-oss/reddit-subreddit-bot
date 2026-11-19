from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, model_validator
from app.models.content_source import SourceType

# Field each source type needs before content generation can use it.
_REQUIRED_FIELD_BY_TYPE = {
    SourceType.RSS: "feed_url",
    SourceType.TOPIC: "topic",
    SourceType.SUBREDDIT_SCRAPE: "target_subreddit",
}


class SourceCreate(BaseModel):
    name: str
    source_type: SourceType
    feed_url: Optional[str] = None
    topic: Optional[str] = None
    topic_keywords: Optional[List[str]] = None
    target_subreddit: Optional[str] = None
    config: Optional[Dict[str, Any]] = None

    @model_validator(mode="after")
    def check_required_field_for_type(self) -> "SourceCreate":
        field = _REQUIRED_FIELD_BY_TYPE.get(self.source_type)
        if field is not None:
            value = getattr(self, field)
            if value is None or not value.strip():
                raise ValueError(
                    f"{field} is required for source_type '{self.source_type.value}'"
                )
        return self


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
