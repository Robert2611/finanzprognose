from app.settings import Settings

import pytest


@pytest.mark.contract("SETTINGS-001")
def test_string_variables_are_copied_verbatim():
    """SETTINGS-001: path and credential variables map 1:1 onto the fields."""
    s = Settings.from_env({"DB_PATH": "/x/db.sqlite", "BASIC_AUTH_USER": "robert", "BASIC_AUTH_PASSWORD": "pw"})
    assert (s.db_path, s.auth_user, s.auth_password) == ("/x/db.sqlite", "robert", "pw")


@pytest.mark.contract("SETTINGS-001")
def test_app_user_is_not_the_login_user():
    """SETTINGS-001: APP_USER is app-host's uid:gid of the container (B-033), never the login user."""
    s = Settings.from_env({"APP_USER": "999:987", "APP_PASSWORD": "old"})
    assert (s.auth_user, s.auth_password) == ("admin", "")


@pytest.mark.contract("SETTINGS-003")
def test_unset_variables_fall_back_to_defaults():
    """SETTINGS-003: an empty environment gives the dataclass defaults."""
    assert Settings.from_env({}) == Settings()
    assert Settings.from_env({"DB_PATH": "/x/db.sqlite"}) == Settings(db_path="/x/db.sqlite")


@pytest.mark.contract("SETTINGS-004")
def test_version_and_status_dir():
    """SETTINGS-004: APP_VERSION / APP_HOST_STATUS_DIR are copied; unset they are "dev" and "/app-host-status"."""
    s = Settings.from_env({"APP_VERSION": "v1.4.0", "APP_HOST_STATUS_DIR": "/status"})
    assert (s.app_version, s.status_dir) == ("v1.4.0", "/status")
    d = Settings.from_env({})
    assert (d.app_version, d.status_dir) == ("dev", "/app-host-status")
