"""The files app-host reads from the image (B-033): app-host/app.yaml, app-host/compose.yml, Dockerfile."""
import re
from pathlib import Path

import pytest
import yaml
from app_host_client import load_description

ROOT = Path(__file__).resolve().parents[3]
APP_YAML = ROOT / "app-host" / "app.yaml"
COMPOSE = ROOT / "app-host" / "compose.yml"


@pytest.fixture(scope="module")
def description():
    return load_description(APP_YAML)   # raises DescriptionError with field and reason


@pytest.fixture(scope="module")
def service():
    compose = yaml.safe_load(COMPOSE.read_text("utf-8"))
    assert list(compose["services"]) == ["app"]
    return compose["services"]["app"]


@pytest.mark.contract("DEPLOY-APPHOST-001")
def test_app_yaml_is_valid_and_describes_this_app(description):
    """DEPLOY-APPHOST-001: app.yaml passes the client's validator and names image, port, database, health, export and backup."""
    assert description.name == "finanzprognose"
    assert description.image == "ghcr.io/robert2611/finanzprognose"
    assert description.default_port == 8080
    assert str(description.database) == "finanzen.sqlite"
    assert description.health_check_path == "/healthz"
    assert description.export_command == ("python", "-m", "app.export")
    assert (description.backup.schedule, description.backup.time) == ("daily", "03:00")


@pytest.mark.contract("DEPLOY-APPHOST-002")
def test_settings_are_login_user_and_secret_password(description):
    """DEPLOY-APPHOST-002: the settings are the login user and its secret password, none named APP_*."""
    assert [(s.name, s.secret) for s in description.settings] == [("BASIC_AUTH_USER", False), ("BASIC_AUTH_PASSWORD", True)]
    assert not any(s.name.startswith("APP_") for s in description.settings)


@pytest.mark.contract("DEPLOY-APPHOST-003")
def test_compose_runs_one_service_as_app_host_with_data_and_status(service, description):
    """DEPLOY-APPHOST-003: one service `app`, app-host's image/user/port, /data and the read-only status folder."""
    assert service["image"] == "${APP_IMAGE}"
    assert service["user"] == "${APP_USER}"
    assert service["ports"] == ["${APP_PORT}:8000"]
    assert "container_name" not in service
    env = service["environment"]
    assert "${APP_DATA_DIR}:/data" in service["volumes"]
    assert env["DB_PATH"] == f"/data/{description.database}"
    assert f"${{APP_STATUS_DIR}}:{env['APP_HOST_STATUS_DIR']}:ro" in service["volumes"]
    for s in description.settings:
        assert env[s.name] == f"${{{s.name}}}"


@pytest.mark.contract("DEPLOY-APPHOST-004")
def test_dockerfile_ships_the_files_on_python_313():
    """DEPLOY-APPHOST-004: the image carries app-host/ at /app-host and builds on Python >= 3.13."""
    dockerfile = (ROOT / "Dockerfile").read_text("utf-8")
    assert re.search(r"^COPY app-host /app-host$", dockerfile, re.M)
    major, minor = map(int, re.search(r"^FROM python:(\d+)\.(\d+)", dockerfile, re.M).groups())
    assert (major, minor) >= (3, 13)


@pytest.mark.contract("DEPLOY-APPHOST-005")
@pytest.mark.app_settings(auth_password="s3cret")
def test_health_check_path_is_open_while_auth_is_on(anon_client, description):
    """DEPLOY-APPHOST-005: the health check app-host polls answers 200 without credentials."""
    assert anon_client.get("/api/state").status_code == 401
    assert anon_client.get(description.health_check_path).status_code == 200
