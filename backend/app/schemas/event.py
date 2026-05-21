from pydantic import BaseModel, Field
from datetime import datetime
from typing import Any

class EventIn(BaseModel):
    event_name: str = Field(..., min_length=1, max_length=255)
    properties: dict[str, Any] = Field(default_factory=dict)
    timestamp: datetime | None = None
    source: str = "api"

class EventBatchIn(BaseModel):
    events: list[EventIn] = Field(..., max_length=1000)

class EventOut(BaseModel):
    id: str
    event_name: str
    source: str
    properties: dict
    timestamp: datetime
    model_config = {"from_attributes": True}

class ApiKeyCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)

class ApiKeyOut(BaseModel):
    id: str
    name: str
    created_at: datetime
    last_used_at: datetime | None
    revoked_at: datetime | None
    model_config = {"from_attributes": True}

class ApiKeyCreated(ApiKeyOut):
    key: str