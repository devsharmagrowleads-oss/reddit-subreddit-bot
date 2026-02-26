from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # Database
    DATABASE_URL: str = "postgresql+asyncpg://postgres:password@localhost:5432/reddit_bot"
    DATABASE_URL_SYNC: str = "postgresql://postgres:password@localhost:5432/reddit_bot"

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"

    # Reddit API
    REDDIT_CLIENT_ID: str = ""
    REDDIT_CLIENT_SECRET: str = ""
    REDDIT_USERNAME: str = ""
    REDDIT_PASSWORD: str = ""
    REDDIT_USER_AGENT: str = "SubredditBot/1.0"

    # Target Subreddit
    SUBREDDIT_NAME: str = ""

    # Claude AI
    ANTHROPIC_API_KEY: str = ""

    # App
    SECRET_KEY: str = "change-this-secret-key"
    APP_ENV: str = "development"

    # Posting Settings
    POSTS_PER_DAY: int = 4
    MIN_COMMENT_DELAY_MINUTES: int = 5
    MAX_COMMENT_DELAY_MINUTES: int = 30
    MIN_POST_INTERVAL_HOURS: float = 3.0

    model_config = {"env_file": ".env", "extra": "ignore"}


settings = Settings()
