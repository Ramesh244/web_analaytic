from fastapi import WebSocket
from typing import Dict
import asyncio, json
import redis.asyncio as aioredis
from app.core.config import settings


class ConnectionManager:
    def __init__(self):
        self.active: Dict[str, list[WebSocket]] = {}

    async def connect(self, dashboard_id: str, ws: WebSocket):
        await ws.accept()
        self.active.setdefault(dashboard_id, []).append(ws)

    def disconnect(self, dashboard_id: str, ws: WebSocket):
        self.active.get(dashboard_id, []).remove(ws)

    async def broadcast(self, dashboard_id: str, message: dict):
        dead = []
        for ws in self.active.get(dashboard_id, []):
            try:
                await ws.send_json(message)
            except Exception:
                dead.append(ws)
        for ws in dead:
            self.disconnect(dashboard_id, ws)


manager = ConnectionManager()