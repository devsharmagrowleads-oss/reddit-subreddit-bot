import enum
from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, Enum, Boolean, JSON
from app.core.database import Base


class SourceType(str, enum.Enum):
    RSS = "rss"
    TOPIC = "topic"
    SUBREDDIT_SCRAPE = "subreddit_scrape"
    MANUAL = "manual"


class ContentSource(Base):
    __tablename__ = "content_sources"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False)
    source_type = Column(Enum(SourceType), nullable=False)
    is_active = Column(Boolean, default=True)

    # For RSS feeds
    feed_url = Column(String(2000), nullable=True)

    # For topic pillars
    topic = Column(String(200), nullable=True)
    topic_keywords = Column(JSON, nullable=True)  # list of keywords

    # For subreddit scraping
    target_subreddit = Column(String(100), nullable=True)

    # Config
    config = Column(JSON, nullable=True)  # flexible config per source type

    last_fetched_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
