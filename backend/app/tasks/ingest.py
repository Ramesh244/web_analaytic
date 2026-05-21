from app.tasks.celery_app import celery_app
import structlog

log = structlog.get_logger()


@celery_app.task(bind=True, max_retries=3, default_retry_delay=5)
def process_event_batch(self, org_id: str, events: list[dict]):
    try:
        log.info("Processing event batch", org_id=org_id, count=len(events))
        # Async DB operations happen in the router; this task handles
        # any heavy downstream processing (webhooks, ML scoring, etc.)
        return {"processed": len(events)}
    except Exception as exc:
        log.error("Failed to process batch", error=str(exc))
        raise self.retry(exc=exc)