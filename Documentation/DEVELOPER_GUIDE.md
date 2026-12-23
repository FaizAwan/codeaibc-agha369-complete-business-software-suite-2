# Developer Guide

## Stack
Python 3.10+ **standard library only** at runtime: `sqlite3` (per-app DB),
`tkinter` (GUI), `hashlib.pbkdf2_hmac` (passwords). No CDN/cloud/APIs.
PyInstaller + Inno Setup are build-time tools on Windows only.

## Layout
- `Core/database.py` — schema, Database (backup/restore/settings/audit), Auth.
- `Core/engine.py` — BusinessEngine: customers, suppliers, inventory, POS
  sales+invoice, purchases, expenses, dashboard, returns, payroll.
- `Core/specialized.py` — Phase 3: status flows per module keyword,
  `SpecializedService` (persisted `spec_records`, forward-only transitions,
  validation hooks e.g. IMEI Luhn, expiry dates), 30+ tested calculators
  (recipe costing, fee/grade/attendance, membership expiry, jewellery,
  hotel, courier COD, NGO funds, BOM, solar, paint, wholesale, credit…),
  mapped to categories in `CALC_BY_CATEGORY`.
- `Core/permissions.py` — role → permission sets, `require()` guard.
- `Core/reports.py` — daily/P&L/inventory valuation/customer ledger/balance
  sheet (estimate), CSV export (users table blocked), stdlib PDF writer.
- `Core/gui.py` — per-app tkinter GUI (6 tabs). Import-safe headless.
- `Core/registry.json` — all 78 apps: category + specialized modules.
- `BusinessSoftware/<Category>/<App>/` — `config.json`, `app.py`
  (`--gui` for GUI, plain run prints dashboard), own `data.db` at runtime.
- `MainLauncher.py` — search/favourites/recent/open; `--list/--search/--version`.
- `Tests/` — `python -m unittest discover Tests` (37 tests incl. smoke test
  that instantiates all 78 apps).

## Add a business
Add entry to `Core/registry.json`, create folder with `config.json` +
copy any `app.py`. Add calculators to `CALC_BY_CATEGORY` if needed.

## Build Windows exe + installer (must run on Windows)
PyInstaller cannot cross-compile, so no .exe is produced on Linux.
On a Windows PC: `Installers\build_windows.bat`
(→ `dist\CompleteBusinessSoftwareSuite.exe`, and with Inno Setup 6 →
`Installers\Output\CompleteBusinessSoftwareSuite-Setup.exe`).

## Migrations
Schema uses `CREATE TABLE IF NOT EXISTS`; new tables (e.g. `spec_records`)
are added automatically on open without touching existing data. Back up
before upgrading.
