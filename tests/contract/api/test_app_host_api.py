"""GET /api/app-host/status and /app-host-warning.js (B-033)."""
import json
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
from app_host_client import warning_js


def write_status(settings, *, age=timedelta(0), error=None, nas_mounted=True, latest="v2.0.0"):
    """The status file app-host writes for the app every minute (format version 1)."""
    written = (datetime.now(UTC) - age).isoformat(timespec="seconds").replace("+00:00", "Z")
    data = {
        "format_version": 1,
        "written_at": written,
        "app_host_url": "http://192.168.1.20:8090/apps/finanzprognose",
        "backup": {"last_success_at": "2026-12-20T02:00:05Z", "error": error, "nas_mounted": nas_mounted},
        "update": {"installed_version": "v2.0.0", "latest_version": latest},
    }
    (Path(settings.status_dir) / "status.json").write_text(json.dumps(data), "utf-8")


@pytest.mark.contract("API-APPHOST-001")
def test_current_status_file_is_ok(client, settings):
    """API-APPHOST-001: a current, valid status file -> ok, no problems, versions and the link."""
    write_status(settings, latest="v2.1.0")
    body = client.get("/api/app-host/status").json()
    assert body["ok"] is True and body["problems"] == []
    assert (body["installed_version"], body["latest_version"], body["update_available"]) == ("v2.0.0", "v2.1.0", True)
    assert body["app_host_url"] == "http://192.168.1.20:8090/apps/finanzprognose"
    assert body["last_backup_at"] == "2026-12-20T02:00:05Z"


@pytest.mark.contract("API-APPHOST-002")
def test_failed_backup_and_missing_nas_are_problems(client, settings):
    """API-APPHOST-002: a failed backup and an unmounted NAS are reported as problems."""
    write_status(settings, error="NAS nicht eingebunden", nas_mounted=False)
    body = client.get("/api/app-host/status").json()
    assert body["ok"] is False
    assert set(body["problems"]) == {"backup_failed", "nas_not_mounted"}
    assert body["backup_error"] == "NAS nicht eingebunden"


@pytest.mark.contract("API-APPHOST-003")
@pytest.mark.parametrize("content", [None, "not json", '{"format_version": 1}'])
def test_missing_or_invalid_file_means_unreachable(client, settings, content):
    """API-APPHOST-003: missing or invalid status file -> app_host_unreachable, still 200."""
    if content is not None:
        (Path(settings.status_dir) / "status.json").write_text(content, "utf-8")
    r = client.get("/api/app-host/status")
    assert r.status_code == 200
    assert r.json()["ok"] is False and r.json()["problems"] == ["app_host_unreachable"]


@pytest.mark.contract("API-APPHOST-003")
def test_outdated_file_means_unreachable(client, settings):
    """API-APPHOST-003: a status file older than 10 minutes -> app_host_unreachable."""
    write_status(settings, age=timedelta(minutes=11))
    assert client.get("/api/app-host/status").json()["problems"] == ["app_host_unreachable"]


@pytest.mark.contract("API-APPHOST-004")
def test_warning_component_is_served_as_javascript(client):
    """API-APPHOST-004: /app-host-warning.js is the client's component, unchanged, as JavaScript."""
    r = client.get("/app-host-warning.js")
    assert r.status_code == 200
    assert r.headers["content-type"].startswith("text/javascript")
    assert r.content == warning_js()
