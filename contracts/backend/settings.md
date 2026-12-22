# settings — runtime configuration from environment variables
ID prefix: SETTINGS
Layer: backend

## Purpose
Turns the environment variables of a production deployment into the per-app `Settings`
object, so nothing else in the app reads the environment.

## Interface
`Settings.from_env(env: Mapping[str, str] = os.environ) -> Settings` (`app/settings.py`).
`Settings` is a frozen dataclass with the fields `db_path`, `auth_user`, `auth_password`,
`app_version` and `status_dir` (defaults in `ENVIRONMENT.md` §2). In production the variables
come from `app-host/compose.yml` (B-033).

## Dependencies & side effects
Reads only the mapping it is given. No files, no DB.

## Behavior clauses

- `SETTINGS-001` [TEST] `DB_PATH`, `BASIC_AUTH_USER` and `BASIC_AUTH_PASSWORD` are copied
  verbatim into `db_path`, `auth_user` and `auth_password`. `APP_USER` and `APP_PASSWORD` are
  not read: app-host sets `APP_USER` to the uid:gid the container runs as (B-033).
- `SETTINGS-004` [README] `APP_VERSION` and `APP_HOST_STATUS_DIR` are copied into
  `app_version` and `status_dir`; unset they are `"dev"` and `"/app-host-status"`.
- `SETTINGS-003` [TEST] A variable that is not set falls back to the dataclass default, so
  `Settings.from_env({}) == Settings()`.

`SETTINGS-002` (the backup flags) was retired with the app's own backup in B-033.

## Examples
- `{"DB_PATH": "/x/db.sqlite"}` → `db_path="/x/db.sqlite"`, everything else default.

## Out of scope / not specified
- Validation of the values; `from_env` does none.

## Open questions
None.
