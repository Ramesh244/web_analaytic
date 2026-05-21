from celery import Celery
from app.core.config import settings

celery_app = Celery(
    "analytics",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
    include=["app.tasks.ingest", "app.tasks.alerts"],
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_acks_late=True,
    task_reject_on_worker_lost=True,
    task_max_retries=3,
    beat_schedule={
        "evaluate-alerts-every-minute": {
            "task": "app.tasks.alerts.evaluate_all_alerts",
            "schedule": 60.0,
        },
    },
)