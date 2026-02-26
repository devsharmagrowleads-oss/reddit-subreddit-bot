from datetime import date, datetime
from typing import List
from pydantic import BaseModel


class AnalyticsResponse(BaseModel):
    id: int
    date: date
    posts_created: int
    posts_published: int
    comments_created: int
    comments_published: int
    total_post_upvotes: int
    total_comment_upvotes: int
    total_engagement: int
    subscriber_count: int
    active_users: int

    model_config = {"from_attributes": True}


class AnalyticsSummary(BaseModel):
    total_posts: int
    total_comments: int
    total_upvotes: int
    subscriber_count: int
    daily_stats: List[AnalyticsResponse]
