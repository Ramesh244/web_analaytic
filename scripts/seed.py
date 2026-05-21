"""Seed the database with sample org, user, events, and a dashboard."""
import asyncio, secrets, hashlib, uuid
from datetime import datetime, timezone, timedelta
import random

async def seed():
    import sys; sys.path.insert(0, "backend")
    from app.core.database import AsyncSessionLocal, engine, Base
    from app.core.security import hash_password
    from app.models.user import User, Organization, OrgMember, Role, ApiKey
    from app.models.event import Event
    from app.models.dashboard import Dashboard, Widget

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with AsyncSessionLocal() as db:
        user = User(email="demo@analytics.com", hashed_password=hash_password("demo1234"), full_name="Demo User")
        db.add(user)
        await db.flush()

        org = Organization(name="Demo Organization", slug="demo-org-" + secrets.token_hex(4))
        db.add(org)
        await db.flush()

        db.add(OrgMember(user_id=user.id, org_id=org.id, role=Role.owner))

        raw_key = "ak_demo_" + secrets.token_hex(16)
        db.add(ApiKey(org_id=org.id, name="Demo API Key", key_hash=hashlib.sha256(raw_key.encode()).hexdigest()))

        event_names = ["page_view", "click", "purchase", "signup", "error"]
        now = datetime.now(timezone.utc)
        events = [
            Event(org_id=org.id, event_name=random.choice(event_names),
                  source="seed", properties={"page": f"/page-{random.randint(1, 10)}"},
                  timestamp=now - timedelta(hours=random.randint(0, 24*7)))
            for _ in range(500)
        ]
        db.add_all(events)

        dashboard = Dashboard(org_id=org.id, name="Web Analytics", description="Sample dashboard", refresh_interval=30)
        db.add(dashboard)
        await db.flush()

        db.add(Widget(dashboard_id=dashboard.id, org_id=org.id, widget_type="kpi", title="Total Events",
                      query_config={}, position={"x": 0, "y": 0, "w": 3, "h": 2}, time_range="7d"))
        db.add(Widget(dashboard_id=dashboard.id, org_id=org.id, widget_type="line", title="Events Over Time",
                      query_config={"event_name": "page_view"}, position={"x": 3, "y": 0, "w": 6, "h": 4}, time_range="7d"))

        await db.commit()
        print(f"""
Seed complete!
  Email:    demo@analytics.com
  Password: demo1234
  API Key:  {raw_key}
  Org ID:   {org.id}
""")

asyncio.run(seed())