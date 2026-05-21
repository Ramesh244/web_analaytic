from app.tasks.celery_app import celery_app
import structlog

log = structlog.get_logger()


@celery_app.task
def evaluate_all_alerts():
    """Celery Beat task: evaluates all active alert rules."""
    log.info("Evaluating alert rules")
    # Import here to avoid circular imports at module load time
    import asyncio
    from app.core.database import AsyncSessionLocal
    from app.models.alert import AlertRule, AlertStatus, AlertHistory
    from sqlalchemy import select

    async def _run():
        async with AsyncSessionLocal() as db:
            res = await db.execute(
                select(AlertRule).where(AlertRule.status == AlertStatus.active)
            )
            rules = res.scalars().all()
            log.info(f"Found {len(rules)} active alert rules")
            # Evaluation logic: query metric, compare threshold, fire notification
            for rule in rules:
                try:
                    _check_rule(rule)
                except Exception as e:
                    log.error("Alert eval error", rule_id=str(rule.id), error=str(e))

    asyncio.run(_run())


def _check_rule(rule):
    """Stub: replace with real metric query + threshold comparison."""
    pass


@celery_app.task
def send_alert_notification(rule_id: str, channel: str, payload: dict):
    import httpx
    if channel == "webhook" and payload.get("url"):
        try:
            httpx.post(payload["url"], json=payload, timeout=10)
        except Exception as e:
            log.error("Webhook delivery failed", error=str(e))