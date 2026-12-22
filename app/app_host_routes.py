"""What the app needs from app-host (B-033): its status file and the warning component.

app-host writes `status.json` into `Settings.status_dir` every minute; the app only reads it.
`/api/app-host/status` returns it as `StatusView.to_dict()` of `app_host_client`, and
`/app-host-warning.js` serves the warning component from the same package, which shows that
status in the page. Both are behind the app's Basic auth like every other route.
"""
from pathlib import Path

from app_host_client import read_status, warning_js
from fastapi import APIRouter, Depends
from fastapi.responses import Response

from .settings import Settings, get_settings

router = APIRouter()


@router.get("/api/app-host/status")
def app_host_status(s: Settings = Depends(get_settings)) -> dict:
    """Never fails: a missing or invalid status file reads as "app-host not reachable"."""
    return read_status(Path(s.status_dir)).to_dict()


@router.get("/app-host-warning.js", include_in_schema=False)
def app_host_warning_js() -> Response:
    return Response(warning_js(), media_type="text/javascript; charset=utf-8")
