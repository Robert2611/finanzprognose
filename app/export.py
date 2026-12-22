"""Export command for app-host (B-033): `python -m app.export` prints the same JSON as
`GET /api/export` to stdout. app-host runs it with `docker exec` after each backup and stores
the output next to the database copy, so every backup also has a readable version.

Reads the database only, and fails (exit code 1, message on stderr) when it doesn't exist
rather than creating an empty one.
"""
import json
import os
import sys

from . import db
from .settings import Settings


def main(settings: Settings | None = None) -> int:
    s = settings or Settings.from_env()
    if not os.path.isfile(s.db_path):
        print(f"database not found: {s.db_path}", file=sys.stderr)
        return 1
    with db.read(s.db_path) as conn:
        data = db.export_all(conn)
    json.dump(data, sys.stdout, ensure_ascii=False, indent=1)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
