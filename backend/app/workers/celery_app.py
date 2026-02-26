from celery import Celery
from celery.schedules import crontab
from app.core.config import settings

celery_app = Celery(
    "reddit_bot",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL,
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_acks_late=True,
    worker_prefetch_multiplier=1,
)

# Scheduled tasks
celery_app.conf.beat_schedule = {
    # Generate new content drafts every 6 hours
    "generate-content": {
        "task": "app.workers.tasks.generate_content_task",
        "schedule": crontab(minute=0, hour="*/6"),
    },
    # Check for approved posts to publish (every 30 min during active hours)
    "publish-posts": {
        "task": "app.workers.tasks.publish_scheduled_posts_task",
        "schedule": crontab(minute="*/30"),
    },
    # Scan for new member posts and generate comments (every 15 min)
    "scan-and-comment": {
        "task": "app.workers.tasks.scan_and_generate_comments_task",
        "schedule": crontab(minute="*/15"),
    },
    # Publish approved comments (every 10 min)
    "publish-comments": {
        "task": "app.workers.tasks.publish_approved_comments_task",
        "schedule": crontab(minute="*/10"),
    },
    # Update analytics daily
    "update-analytics": {
        "task": "app.workers.tasks.update_analytics_task",
        "schedule": crontab(minute=0, hour=0),
    },
}
