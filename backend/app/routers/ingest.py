from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from app.core.database import get_db
from app.models.user import ApiKey, Organization
from app.models.event import Event
from app.schemas.event import EventIn, EventBatchIn, EventOut, ApiKeyCreate, ApiKeyOut, ApiKeyCreated
from app.core.deps import get_current_user
from app.models.user import User
from datetime import datetime, timezone
import uuid, secrets, hashlib

router = APIRouter(prefix="/ingest", tags=["ingest"])


async def get_org_from_api_key(x_api_key: str | None = Header(None), db: AsyncSession = Depends(get_db)):
    if not x_api_key:
        raise HTTPException(status_code=401, detail="API key required")
    key_hash = hashlib.sha256(x_api_key.encode()).hexdigest()
    result = await db.execute(select(ApiKey).where(ApiKey.key_hash == key_hash, ApiKey.revoked_at == None))
    api_key = result.scalar_one_or_none()
    if not api_key:
        raise HTTPException(status_code=401, detail="Invalid API key")
    await db.execute(update(ApiKey).where(ApiKey.id == api_key.id).values(last_used_at=datetime.now(timezone.utc)))
    await db.commit()
    return api_key.org_id


@router.post("/events", status_code=201)
async def ingest_event(body: EventIn, org_id: str = Depends(get_org_from_api_key), db: AsyncSession = Depends(get_db)):
    event = Event(
        org_id=org_id,
        event_name=body.event_name,
        source=body.source,
        properties=body.properties,
        timestamp=body.timestamp or datetime.now(timezone.utc),
    )
    db.add(event)
    await db.commit()
    return {"id": str(event.id), "message": "Event ingested"}


@router.post("/events/batch", status_code=201)
async def ingest_batch(body: EventBatchIn, org_id: str = Depends(get_org_from_api_key), db: AsyncSession = Depends(get_db)):
    now = datetime.now(timezone.utc)
    events = [
        Event(org_id=org_id, event_name=e.event_name, source=e.source, properties=e.properties, timestamp=e.timestamp or now)
        for e in body.events
    ]
    db.add_all(events)
    await db.commit()
    return {"count": len(events), "message": "Batch ingested"}


@router.post("/api-keys", response_model=ApiKeyCreated)
async def create_api_key(body: ApiKeyCreate, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    from sqlalchemy import select
    from app.models.user import OrgMember
    member_res = await db.execute(select(OrgMember).where(OrgMember.user_id == current_user.id))
    member = member_res.scalars().first()
    if not member:
        raise HTTPException(status_code=403, detail="No organization")
    raw_key = "ak_" + secrets.token_hex(32)
    key_hash = hashlib.sha256(raw_key.encode()).hexdigest()
    api_key = ApiKey(org_id=member.org_id, name=body.name, key_hash=key_hash)
    db.add(api_key)
    await db.commit()
    await db.refresh(api_key)
    return ApiKeyCreated(
        id=api_key.id, name=api_key.name, created_at=api_key.created_at,
        last_used_at=api_key.last_used_at, revoked_at=api_key.revoked_at, key=raw_key
    )


@router.get("/api-keys", response_model=list[ApiKeyOut])
async def list_api_keys(current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    from app.models.user import OrgMember
    member_res = await db.execute(select(OrgMember).where(OrgMember.user_id == current_user.id))
    member = member_res.scalars().first()
    if not member:
        return []
    result = await db.execute(select(ApiKey).where(ApiKey.org_id == member.org_id))
    return result.scalars().all()


@router.delete("/api-keys/{key_id}")
async def revoke_api_key(key_id: str, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    from datetime import timezone
    await db.execute(update(ApiKey).where(ApiKey.id == key_id).values(revoked_at=datetime.now(timezone.utc)))
    await db.commit()
    return {"message": "Key revoked"}