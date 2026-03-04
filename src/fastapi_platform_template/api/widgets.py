from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query
from sqlalchemy import func, select

from fastapi_platform_template.api.deps import DBSession
from fastapi_platform_template.api.schemas import (
    WidgetCreate,
    WidgetListResponse,
    WidgetResponse,
    WidgetUpdate,
)
from fastapi_platform_template.models import Widget

router = APIRouter(prefix="/widgets", tags=["widgets"])


@router.get("", response_model=WidgetListResponse)
async def list_widgets(
    session: DBSession,
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
) -> WidgetListResponse:
    total_result = await session.execute(select(func.count()).select_from(Widget))
    total = total_result.scalar_one()

    rows = await session.execute(select(Widget).order_by(Widget.id).offset(offset).limit(limit))
    items = list(rows.scalars().all())

    return WidgetListResponse(
        items=[WidgetResponse.model_validate(w) for w in items],
        total=total,
        offset=offset,
        limit=limit,
    )


@router.post("", response_model=WidgetResponse, status_code=201)
async def create_widget(body: WidgetCreate, session: DBSession) -> Widget:
    widget = Widget(name=body.name)
    session.add(widget)
    await session.commit()
    await session.refresh(widget)
    return widget


@router.get("/{widget_id}", response_model=WidgetResponse)
async def get_widget(widget_id: int, session: DBSession) -> Widget:
    widget = await session.get(Widget, widget_id)
    if widget is None:
        raise HTTPException(status_code=404, detail="Widget not found")
    return widget


@router.patch("/{widget_id}", response_model=WidgetResponse)
async def update_widget(widget_id: int, body: WidgetUpdate, session: DBSession) -> Widget:
    if not body.model_fields_set:
        raise HTTPException(status_code=422, detail="No fields to update")
    widget = await session.get(Widget, widget_id)
    if widget is None:
        raise HTTPException(status_code=404, detail="Widget not found")
    for field in body.model_fields_set:
        setattr(widget, field, getattr(body, field))
    await session.commit()
    await session.refresh(widget)
    return widget


@router.delete("/{widget_id}", status_code=204)
async def delete_widget(widget_id: int, session: DBSession) -> None:
    widget = await session.get(Widget, widget_id)
    if widget is None:
        raise HTTPException(status_code=404, detail="Widget not found")
    await session.delete(widget)
    await session.commit()
