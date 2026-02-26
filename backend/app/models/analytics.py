from datetime import datetime, date
from sqlalchemy import Column, Integer, Date, DateTime
from app.core.database import Base


class DailyAnalytics(Base):
    __tablename__ = "daily_analytics"

    id = Column(Integer, primary_key=True, index=True)
    date = Column(Date, unique=True, nullable=False, index=True)

    posts_created = Column(Integer, default=0)
    posts_published = Column(Integer, default=0)
    comments_created = Column(Integer, default=0)
    comments_published = Column(Integer, default=0)

    total_post_upvotes = Column(Integer, default=0)
    total_comment_upvotes = Column(Integer, default=0)
    total_engagement = Column(Integer, default=0)  # upvotes + comments received

    subscriber_count = Column(Integer, default=0)
    active_users = Column(Integer, default=0)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
