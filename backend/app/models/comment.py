import enum
from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, Enum
from app.core.database import Base


class CommentStatus(str, enum.Enum):
    DRAFT = "draft"
    PENDING_REVIEW = "pending_review"
    APPROVED = "approved"
    POSTED = "posted"
    REJECTED = "rejected"
    FAILED = "failed"


class CommentStyle(str, enum.Enum):
    EXPERT = "expert"
    ENGAGEMENT = "engagement"
    WELCOME = "welcome"
    MIXED = "mixed"


class Comment(Base):
    __tablename__ = "comments"

    id = Column(Integer, primary_key=True, index=True)
    body = Column(Text, nullable=False)
    style = Column(Enum(CommentStyle), default=CommentStyle.MIXED)
    status = Column(Enum(CommentStatus), default=CommentStatus.DRAFT, index=True)

    # The Reddit post this is a reply to
    target_reddit_post_id = Column(String(20), nullable=False)
    target_post_title = Column(String(300), nullable=True)
    target_post_author = Column(String(100), nullable=True)

    # Reddit details (after posting)
    reddit_comment_id = Column(String(20), nullable=True)
    upvotes = Column(Integer, default=0)

    # Timing
    scheduled_at = Column(DateTime, nullable=True)
    posted_at = Column(DateTime, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
