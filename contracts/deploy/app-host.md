# Deploy — files for app-host
ID prefix: DEPLOY-APPHOST
Layer: deploy

## Purpose
The app is installed, backed up and updated by app-host (B-033). The image carries the two
files app-host reads: `/app-host/app.yaml` (description file) and `/app-host/compose.yml`.
Both live in `app-host/` in this repository. The contract for them is app-host's
(`architecture.md` there, schema `app.schema.json` in `app-host-client`).

## Behavior clauses

- `DEPLOY-APPHOST-001` [README] `app-host/app.yaml` passes the validator of `app-host-client`
  and names image `ghcr.io/robert2611/finanzprognose`, default port 8080, database
  `finanzen.sqlite`, health check `/healthz`, the export command `python -m app.export` and a
  daily backup at 03:00.
- `DEPLOY-APPHOST-002` [README] The settings in `app.yaml` are the login user and its password
  (secret), and none of them starts with `APP_`.
- `DEPLOY-APPHOST-003` [README] `app-host/compose.yml` defines exactly one service `app` with
  image `${APP_IMAGE}`, user `${APP_USER}`, port `${APP_PORT}` → 8000, `${APP_DATA_DIR}`
  mounted at `/data` (where `DB_PATH` points, matching `database` in `app.yaml`) and
  `${APP_STATUS_DIR}` mounted read-only at `APP_HOST_STATUS_DIR`. It passes every setting of
  `app.yaml` into the container and sets no `container_name`.
- `DEPLOY-APPHOST-004` [README] The Dockerfile copies `app-host/` to `/app-host` and builds
  on Python 3.13 or newer (needed by `app-host-client`).
- `DEPLOY-APPHOST-005` [README] The health check path answers `200` without credentials
  while a password is set (AUTH-003).

## Out of scope / not specified
- Building and running the image; the release workflow does that.
