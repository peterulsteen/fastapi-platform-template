from __future__ import annotations

from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, StringConstraints

WidgetName = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=255)]


class WidgetCreate(BaseModel):
    name: WidgetName


class WidgetUpdate(BaseModel):
    name: WidgetName | None = None


class WidgetResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    created_at: datetime
    updated_at: datetime


class WidgetListResponse(BaseModel):
    items: list[WidgetResponse]
    total: int
    offset: int
    limit: int
