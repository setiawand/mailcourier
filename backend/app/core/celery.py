from celery import Celery
from app.core.config import settings

# Create Celery instance
celery_app = Celery(
    "mailcourier",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
    include=["app.workers.email_tasks", "app.workers.campaign_tasks"]
)

# Configure Celery
celery_app.conf.update(
    task_serializer=settings.CELERY_TASK_SERIALIZER,
    result_serializer=settings.CELERY_RESULT_SERIALIZER,
    accept_content=settings.CELERY_ACCEPT_CONTENT,
    timezone=settings.CELERY_TIMEZONE,
    enable_utc=settings.CELERY_ENABLE_UTC,
    task_track_started=True,
    task_time_limit=30 * 60,  # 30 minutes
    task_soft_time_limit=25 * 60,  # 25 minutes
    worker_prefetch_multiplier=1,
    worker_max_tasks_per_child=1000,
)

# Task routing
celery_app.conf.task_routes = {
    "app.workers.email_tasks.*": {"queue": "email"},
    "app.workers.campaign_tasks.*": {"queue": "campaign"},
}

# Beat schedule for periodic tasks
celery_app.conf.beat_schedule = {
    "process-pending-campaigns": {
        "task": "app.workers.campaign_tasks.process_pending_campaigns",
        "schedule": 60.0,  # Run every minute
    },
    "cleanup-old-tasks": {
        "task": "app.workers.email_tasks.cleanup_old_email_logs",
        "schedule": 3600.0,  # Run every hour
    },
}

if __name__ == "__main__":
    celery_app.start()