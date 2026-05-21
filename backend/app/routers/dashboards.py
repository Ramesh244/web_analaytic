from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_
from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.user import User, OrgMember
from app.models.dashboard import Dashboard, Widget, SavedQuery
from app.models.event import Event
from app.schemas.dashboard import DashboardCreate, DashboardOut, WidgetCreate, WidgetOut, QueryConfig
import uuid, secrets
from datetime import datetime, timezone, timedelta

router = APIRouter(prefix="/dashboards", tags=["dashboards"])


async def get_org(user: User, db: AsyncSession) -> str:
    res = await db.execute(select(OrgMember).where(OrgMember.user_id == user.id))
    m = res.scalars().first()
    if not m:
        raise HTTPException(403, "No organization")
    return m.org_id


@router.post("", response_model=DashboardOut, status_code=201)
async def create_dashboard(body: DashboardCreate, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    org_id = await get_org(current_user, db)
    d = Dashboard(org_id=org_id, name=body.name, description=body.description, refresh_interval=body.refresh_interval)
    db.add(d)
    await db.commit()
    await db.refresh(d)
    return d


@router.get("", response_model=list[DashboardOut])
async def list_dashboards(current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    org_id = await get_org(current_user, db)
    res = await db.execute(select(Dashboard).where(Dashboard.org_id == org_id))
    return res.scalars().all()


@router.get("/{dashboard_id}", response_model=DashboardOut)
async def get_dashboard(dashboard_id: str, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    org_id = await get_org(current_user, db)
    res = await db.execute(select(Dashboard).where(Dashboard.id == dashboard_id, Dashboard.org_id == org_id))
    d = res.scalar_one_or_none()
    if not d:
        raise HTTPException(404, "Dashboard not found")
    return d


@router.delete("/{dashboard_id}", status_code=204)
async def delete_dashboard(dashboard_id: str, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    org_id = await get_org(current_user, db)
    res = await db.execute(select(Dashboard).where(Dashboard.id == dashboard_id, Dashboard.org_id == org_id))
    d = res.scalar_one_or_none()
    if not d:
        raise HTTPException(404, "Not found")
    await db.delete(d)
    await db.commit()


@router.post("/{dashboard_id}/share")
async def toggle_share(dashboard_id: str, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    org_id = await get_org(current_user, db)
    res = await db.execute(select(Dashboard).where(Dashboard.id == dashboard_id, Dashboard.org_id == org_id))
    d = res.scalar_one_or_none()
    if not d:
        raise HTTPException(404, "Not found")
    d.is_public = not d.is_public
    if d.is_public and not d.public_token:
        d.public_token = secrets.token_urlsafe(32)
    await db.commit()
    return {"is_public": d.is_public, "public_token": d.public_token}


@router.post("/{dashboard_id}/widgets", response_model=WidgetOut, status_code=201)
async def add_widget(dashboard_id: str, body: WidgetCreate, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    org_id = await get_org(current_user, db)
    w = Widget(dashboard_id=dashboard_id, org_id=org_id, **body.model_dump())
    db.add(w)
    await db.commit()
    await db.refresh(w)
    return w


@router.get("/{dashboard_id}/widgets/{widget_id}/data")
async def get_widget_data(dashboard_id: str, widget_id: str, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    org_id = await get_org(current_user, db)
    res = await db.execute(select(Widget).where(Widget.id == widget_id, Widget.org_id == org_id))
    widget = res.scalar_one_or_none()
    if not widget:
        raise HTTPException(404, "Widget not found")

    time_range = widget.time_range
    days = int(time_range.replace("d", "")) if "d" in time_range else 7
    since = datetime.now(timezone.utc) - timedelta(days=days)
    event_name = widget.query_config.get("event_name")

    conditions = [Event.org_id == org_id, Event.timestamp >= since]
    if event_name:
        conditions.append(Event.event_name == event_name)

    if widget.widget_type == "kpi":
        count_res = await db.execute(select(func.count(Event.id)).where(and_(*conditions)))
        return {"value": count_res.scalar(), "label": widget.title}

        # Use date() for MySQL to group by day
        date_trunc = func.date(Event.timestamp)
        q = (select(date_trunc.label("date"), func.count(Event.id).label("count"))
            .where(and_(*conditions)).group_by(date_trunc).order_by(date_trunc))
    result = await db.execute(q)
    rows = result.fetchall()
    return {"data": [{"date": str(r.date), "count": r.count} for r in rows], "label": widget.title}