from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.user import User, OrgMember
from app.models.alert import AlertRule, AlertHistory
from app.schemas.alert import AlertRuleCreate, AlertRuleOut
import uuid

router = APIRouter(prefix="/alerts", tags=["alerts"])


async def get_org(user: User, db: AsyncSession) -> str:
    res = await db.execute(select(OrgMember).where(OrgMember.user_id == user.id))
    m = res.scalars().first()
    if not m:
        raise HTTPException(403, "No organization")
    return m.org_id


@router.post("", response_model=AlertRuleOut, status_code=201)
async def create_alert(body: AlertRuleCreate, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    org_id = await get_org(current_user, db)
    rule = AlertRule(org_id=org_id, **body.model_dump())
    db.add(rule)
    await db.commit()
    await db.refresh(rule)
    return rule


@router.get("", response_model=list[AlertRuleOut])
async def list_alerts(current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    org_id = await get_org(current_user, db)
    res = await db.execute(select(AlertRule).where(AlertRule.org_id == org_id))
    return res.scalars().all()


@router.delete("/{rule_id}", status_code=204)
async def delete_alert(rule_id: str, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    org_id = await get_org(current_user, db)
    res = await db.execute(select(AlertRule).where(AlertRule.id == rule_id, AlertRule.org_id == org_id))
    rule = res.scalar_one_or_none()
    if not rule:
        raise HTTPException(404, "Not found")
    await db.delete(rule)
    await db.commit()


@router.get("/{rule_id}/history")
async def get_history(rule_id: str, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    res = await db.execute(select(AlertHistory).where(AlertHistory.rule_id == rule_id).order_by(AlertHistory.triggered_at.desc()).limit(50))
    rows = res.scalars().all()
    return [{"id": str(r.id), "triggered_at": str(r.triggered_at), "triggered_value": r.triggered_value, "resolved_at": str(r.resolved_at) if r.resolved_at else None} for r in rows]