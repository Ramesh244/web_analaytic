from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from app.websockets.manager import manager

router = APIRouter()


@router.websocket("/ws/{dashboard_id}")
async def websocket_endpoint(dashboard_id: str, ws: WebSocket):
    await manager.connect(dashboard_id, ws)
    try:
        while True:
            data = await ws.receive_text()
            await manager.broadcast(dashboard_id, {"type": "ping", "data": data})
    except WebSocketDisconnect:
        manager.disconnect(dashboard_id, ws)