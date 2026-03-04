from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends

from fastapi_platform_template.settings import Settings, get_settings

router = APIRouter()

SettingsDep = Annotated[Settings, Depends(get_settings)]


@router.get("/info")
async def info(settings: SettingsDep) -> dict[str, str]:
    response: dict[str, str] = {
        "name": settings.app_name,
        "version": settings.app_version,
    }
    if settings.show_environment:
        response["environment"] = settings.environment
    return response
