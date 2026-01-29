from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends

from fastapi_aws_starter.settings import Settings, get_settings

router = APIRouter()

SettingsDep = Annotated[Settings, Depends(get_settings)]


@router.get("/info")
async def info(settings: SettingsDep) -> dict[str, str]:
    return {
        "name": settings.app_name,
        "version": settings.app_version,
        "environment": settings.environment,
    }
