import enum
from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, Enum, Boolean
from app.core.database import Base


class PostStatus(str, enum.Enum):
    DRAFT = "draft"
    PENDING_REVIEW = "pending_review"
    APPROVED = "approved"
    SCHEDULED = "scheduled"
    POSTED = "posted"
    REJECTED = "rejected"
    FAILED = "failed"


class PostType(str, enum.Enum):
    TEXT = "text"
    LINK = "link"
    DISCUSSION = "discussion"
    TIP = "tip"
    RESOURCE = "resource"


class Post(Base):
    __tablename__ = "posts"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(300), nullable=False)
    body = Column(Text, nullable=True)
    url = Column(String(2000), nullable=True)
    post_type = Column(Enum(PostType), default=PostType.TEXT)
    status = Column(Enum(PostStatus), default=PostStatus.DRAFT, index=True)

    # Source tracking
    source_type = Column(String(50), nullable=True)  # ai, rss, trending, manual
    source_id = Column(Integer, nullable=True)  # FK to content_sources if applicable
    source_url = Column(String(2000), nullable=True)

    # Reddit details (after posting)
    reddit_post_id = Column(String(20), nullable=True)
    reddit_url = Column(String(500), nullable=True)
    upvotes = Column(Integer, default=0)
    num_comments = Column(Integer, default=0)

    # Scheduling
    scheduled_at = Column(DateTime, nullable=True)
    posted_at = Column(DateTime, nullable=True)

    # AI metadata
    ai_prompt_used = Column(Text, nullable=True)
    edited_by_user = Column(Boolean, default=False)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
