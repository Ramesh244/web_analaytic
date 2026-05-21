from pydantic import BaseModel
from typing import Any
from datetime import datetime

class AlertRuleCreate(BaseModel):
    name: str
    metric: str
    operator: str
    threshold: float
    duration_minutes: int = 5
    notification_channels: dict[str, Any] = {}

class AlertRuleOut(BaseModel):
    id: str
    name: str
    metric: str
    operator: str
    threshold: float
    duration_minutes: int
    status: str
    notification_channels: dict
    created_at: datetime
    model_config = {"from_attributes": True}