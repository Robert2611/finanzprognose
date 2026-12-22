# Test Environment

Everything a blind test writer needs to run the app, point it at throwaway storage,
simulate app-host's status file, and control time. No implementation reading required.

## 1. Install & run

**Python:** 3.13 (needed by `app-host-client`, B-033). Install deps:

```bash
pip install -r requirements-dev.txt   # = requirements.txt + pytest + httpx
```

`requirements.txt` pins `fastapi==0.115.6`, `uvicorn==0.34.0`, `pydantic==2.10.4` and the
`app-host-client` wheel from an app-host release.
`requirements-dev.txt` adds `pytest==9.2.0`, `httpx==0.28.1`.

**Start the backend (serves the API *and* the frontend):**

```bash
DB_PATH=./data/finanzen.sqlite APP_HOST_STATUS_DIR=./data/status BASIC_AUTH_PASSWORD= \
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 1
```

- The app entry point is `app.main:app`. On startup it runs the DB init (FastAPI
  lifespan). Use the `TestClient` as a context manager
  (`with TestClient(app) as c:`) so the lifespan runs.
- **Always `--workers 1`.** The app assumes a single process (single-writer lock). Do not add workers.
- The frontend is served by the same process: `GET /` returns `index.html`; static
  assets are under `/` (e.g. `/core.js`, `/vendor/lit-html.js`, `/style.css`). There is
  **no build step** — files are served as-is.

**Serve the frontend for browser tests:** point Playwright at `http://localhost:8000/`.
There is no separate dev server; the backend serves the SPA.

## 2. Fresh / temporary SQLite database

- The DB file path is the `DB_PATH` env var (parent directories are created automatically).
  Point it at a temp dir for a clean database:

  ```bash
  export DB_PATH=$(mktemp -d)/finanzen.sqlite
  ```

- For an in-process test harness, don't use env vars at all: build the app with
  `app.main.create_app(Settings(db_path=..., status_dir=..., ...))`
  and wrap it in `TestClient`. `Settings` (`app/settings.py`, frozen dataclass) has these
  fields: `db_path`, `auth_user` (default `admin`), `auth_password` (default empty = auth
  off), `app_version` (default `dev`) and `status_dir` (default `/app-host-status`). Each
  app has its own DB, status dir and auth, so
  differently configured apps can coexist in one process (see `tests/contract/harness/test_harness.py::test_apps_are_isolated`).
  The data layer takes the path explicitly: `db.init(path)`, `db.tx(path)`, `db.read(path)`.
- A brand-new DB starts empty (no accounts/entries/...). `user_version` is set to the
  baseline (1) plus any applied migrations.
- WAL mode means a DB on disk is three files: `finanzen.sqlite`, `-wal`, `-shm`. When
  copying/moving a database, move all three.

## 3. Simulating app-host's status file

Backups and updates are app-host's job (B-033). app-host writes `status.json` (format of
`app-host-client`) into the folder `status_dir` every minute; the app only reads it
(`GET /api/app-host/status`). A test writes that file itself into a temp `status_dir`
(`tests/contract/api/test_app_host_api.py::write_status`): a current file with no error,
one with `backup.error` or `nas_mounted: false`, an outdated `written_at`, or no file at all
(app-host not reachable).

## 4. Seed & fixture data

- No seed data is required or shipped; a fresh DB is empty and the app works from zero
  (the frontend shows a welcome/empty state).
- To create fixtures, drive the public API (`POST /api/accounts`, `POST /api/entries`,
  etc.) rather than writing SQL — writes outside the data layer bypass the audit log and
  triggers and are explicitly forbidden by the data-safety invariants.
- Money everywhere on the wire and in the DB is **integer cents** (e.g. `100000` = 1000,00 €).
- Dates are ISO `YYYY-MM-DD`; forecast start month is `YYYY-MM`.

## 5. Clock & time dependencies

Time enters in several places; a black-box test must be able to pin it:

| Where | What depends on the clock |
|---|---|
| Audit timestamps (`ts`) | UTC ISO-8601 with millisecond precision, set on every write. |
| `created_at` / `updated_at` | Same UTC format; `updated_at` drives optimistic locking. |
| app-host status | `written_at` older than 10 minutes means "app-host not reachable" (`app-host-client`). |
| Forecast default `start` | `date.today()` when `?start=` is omitted. |
| Frontend `today()` / `thisMonth()` | Browser-local date for default form values and default forecast range. |

There is **no injectable clock**. To make time deterministic:
- For *forecast* determinism, always pass explicit inputs: use `?start=YYYY-MM` on
  `/api/forecast`.
- For the app-host status, write `written_at` relative to the current time.
- `TZ` affects all local-time values; set `TZ=Europe/Berlin` (the app default) for
  reproducibility.

## 6. Authentication for tests

- `BASIC_AUTH_PASSWORD=` (empty) **disables auth** — every request is allowed. The existing
  suite runs this way.
- With a non-empty `BASIC_AUTH_PASSWORD`, all paths except `/healthz` require HTTP Basic Auth
  with `BASIC_AUTH_USER` (default `admin`) and `BASIC_AUTH_PASSWORD`. Supply
  `auth=(user, password)` on the HTTP client, or an `Authorization: Basic …` header.

## 7. Testability gaps (seams a black-box test cannot reach)

Each gap below names a dependency a black-box test can't cleanly control, and suggests a
seam. **Do not implement the seam** — record only.

1.–4. *Obsolete:* the gaps of the app's own backup (scheduler timing, retry, file
   timestamps, disk full / slow NAS) went away with it in B-033.
5. ~~**Global/import-time config.**~~ *Closed:* all config lives in a per-app `Settings`
   object (`app/settings.py`). `Settings.from_env()` reads the env vars for production;
   tests pass `Settings(...)` to `create_app()`. No module reads config at import.
6. *Obsolete:* there is no scheduler since B-033.
7. **Browser/DOM.** The repo ships no browser test harness; the frontend is only
   reachable via a real browser. E2E clauses tagged `[BROWSER-REQUIRED]` need Playwright
   (planned) pointed at the served SPA; `[HTTP-checkable]` ones can be verified with
   `TestClient`.
