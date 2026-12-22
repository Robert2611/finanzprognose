"""Runtime configuration, held per app instance.

`Settings.from_env()` reads the environment variables documented in the README and
`app-host/compose.yml`; that is what production (`uvicorn app.main:app`) uses. Tests build a
`Settings` directly and pass it to `main.create_app()`, so several apps with different
configurations (auth on/off, other DB) can live in one process.
Nothing in the app reads these environment variables anywhere else.

Backups and updates are app-host's job (B-033): the app keeps its database in the data
folder app-host mounts at /data and only reads the status file app-host writes to `status_dir`.
"""
import os
from dataclasses import dataclass
from typing import Mapping

from fastapi import Request


@dataclass(frozen=True)
class Settings:
    db_path: str = "/data/finanzen.sqlite"
    auth_user: str = "admin"
    auth_password: str = ""               # empty disables auth
    app_version: str = "dev"              # release tag baked into the image (Dockerfile ARG APP_VERSION)
    status_dir: str = "/app-host-status"  # app-host's status file for this app, mounted read-only

    @classmethod
    def from_env(cls, env: Mapping[str, str] = os.environ) -> "Settings":
        d = cls()
        return cls(
            db_path=env.get("DB_PATH", d.db_path),
            auth_user=env.get("BASIC_AUTH_USER", d.auth_user),
            auth_password=env.get("BASIC_AUTH_PASSWORD", d.auth_password),
            app_version=env.get("APP_VERSION", d.app_version),
            status_dir=env.get("APP_HOST_STATUS_DIR", d.status_dir),
        )


def get_settings(request: Request) -> Settings:
    """FastAPI dependency: the settings of the app serving this request."""
    return request.app.state.settings
