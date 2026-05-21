from pydantic import BaseModel
from typing import Any
from datetime import datetime

class WidgetCreate(BaseModel):
    widget_type: str
    title: str
    query_config: dict[str, Any] = {}
    position: dict[str, int] = {"x": 0, "y": 0, "w": 6, "h": 4}
    time_range: str = "7d"

class WidgetOut(BaseModel):
    id: str
    widget_type: str
    title: str
    query_config: dict
    position: dict
    time_range: str
    model_config = {"from_attributes": True}

class DashboardCreate(BaseModel):
    name: str
    description: str | None = None
    refresh_interval: int = 60

class DashboardOut(BaseModel):
    id: str
    name: str
    description: str | None
    is_public: bool
    public_token: str | None
    refresh_interval: int
    widgets: list[WidgetOut] = []
    created_at: datetime
    model_config = {"from_attributes": True}

class QueryConfig(BaseModel):
    event_name: str | None = None
    aggregation: str = "count"
    group_by: str | None = None
    filters: dict = {}
    time_range: str = "7d"