"""`python -m app.export`, the export command app-host runs after each backup (B-033)."""
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]


def run_export(db_path):
    env = {**os.environ, "DB_PATH": str(db_path)}
    return subprocess.run([sys.executable, "-m", "app.export"], cwd=ROOT, env=env, capture_output=True, text=True, timeout=60)


@pytest.mark.contract("API-EXPORT-006")
def test_export_command_prints_the_api_export(client, seed, settings):
    """API-EXPORT-006: the command prints the same JSON as GET /api/export and exits 0."""
    seed.standard_world()
    result = run_export(settings.db_path)
    assert result.returncode == 0, result.stderr
    printed = json.loads(result.stdout)
    api = client.get("/api/export").json()
    for key in ("accounts", "entries", "adjustments", "checkpoints", "audit_log", "data_version"):
        assert printed[key] == api[key]
    assert "exported_at" in printed


@pytest.mark.contract("API-EXPORT-007")
def test_export_command_fails_without_database(tmp_path):
    """API-EXPORT-007: no database -> exit 1, message on stderr, no file created."""
    db_path = tmp_path / "missing" / "finanzen.sqlite"
    result = run_export(db_path)
    assert result.returncode == 1
    assert "database not found" in result.stderr and result.stdout == ""
    assert not db_path.exists()
