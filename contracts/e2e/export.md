# E2E — export
ID prefix: E2E-BKP
Layer: e2e

## Purpose
The user downloads a JSON export. Backups are done by app-host since B-033; the backup
scenarios E2E-BKP-001..008 and 010 were retired with the app's own backup. The ID prefix stays,
because clause IDs are never reused.

## Preconditions
A database with at least one account.

## Scenarios

- `E2E-BKP-009` [HTTP-checkable] **Given** the app, **when** `GET /api/export`, **then** it
  returns a JSON body with the four data arrays, `audit_log`, `exported_at`, and `data_version`,
  plus a `Content-Disposition` attachment filename `finanzen_export_<date>.json`. [API-EXPORT]

## Out of scope
- Backups, their schedule and restoring them: app-host (`docs/restore.md` there).
