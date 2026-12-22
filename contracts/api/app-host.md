# API — app-host status and warning
ID prefix: API-APPHOST
Layer: api

## Purpose
Backups and updates are done by app-host (B-033). It writes a status file for the app every
minute into a folder mounted read-only at `Settings.status_dir`. The app passes that status
to the page, where the warning component of `app-host-client` shows it.

## Interface
- `GET /api/app-host/status` → `200` with `StatusView.to_dict()` of
  `app_host_client.read_status(status_dir)`:
  `{ok, problems, backup_error, last_backup_at, installed_version, latest_version,
  update_available, app_host_url}`.
- `GET /app-host-warning.js` → `200`, the component `warning_js()` of `app-host-client`, as
  `text/javascript`.

Both are behind the app's Basic auth (AUTH-001), like every route except `/healthz`.

## Dependencies & side effects
Reads `status.json` (or `status.v1.json`) in `status_dir`. Never writes.

## Behavior clauses

- `API-APPHOST-001` [README] With a current, valid status file, `GET /api/app-host/status`
  returns its view: `ok` true, no problems, the versions and the link to app-host.
- `API-APPHOST-002` [README] A status file that reports a failed backup or an unmounted NAS
  gives `ok` false with `backup_failed` / `nas_not_mounted` in `problems`.
- `API-APPHOST-003` [README] A missing, unreadable, invalid or outdated (older than
  10 minutes) status file gives `ok` false with `app_host_unreachable`; the endpoint never
  fails.
- `API-APPHOST-004` [README] `GET /app-host-warning.js` serves the warning component of
  `app-host-client` unchanged, as JavaScript.

## Out of scope / not specified
- The texts of the warning: they belong to `app-host-client`.
