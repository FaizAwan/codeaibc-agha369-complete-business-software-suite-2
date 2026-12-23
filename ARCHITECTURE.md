# Architecture - final status (all phases attempted in this environment)

Phase 1: folder structure (78 apps, 9 categories), shared Core, auth
(PBKDF2), SQLite per app, audit, settings, backup/restore, launcher. DONE.
Phase 2: common modules - customers, suppliers, inventory, POS+invoice,
purchases, expenses, dashboard/accounting summary, CSV, invoice text. DONE.
Phase 3: specialized workflows - Core/specialized.py: persisted records per
module with forward-only status flows (kitchen, delivery, appointments,
repair, orders, memberships, fees, exams, projects, lab, hotel...),
validation hooks (IMEI Luhn, expiry, paid<=amount), alerts (overdue,
due-soon, expired/expiring products, low stock), 30+ calculators mapped by
category. Per-app tkinter GUI (one tab per specialized module + common tabs) + launcher search/favourites/recent.
DONE as a shared engine configured per app.
Phase 4: permissions (admin/manager/cashier/employee), reports (daily, P&L
with COGS, inventory valuation, customer ledger, balance-sheet estimate),
stdlib PDF writer, sales returns, payroll. 37 tests, all passing, including
a smoke test instantiating all 78 apps and a GUI smoke test (virtual display).
Phase 5: PyInstaller spec, Inno Setup .iss, build_windows.bat, user manual,
developer guide. Scripts DONE; actual .exe/installer must be built on Windows
(PyInstaller cannot cross-compile) - NOT bundled, honestly.

## Honest limitations
- 78 apps share one engine + specialized workflow layer configured per app
  (each module gets its own GUI tab/form/status actions); they are not 78
  separately hand-coded applications. Deep visual tools (drawn tooth chart,
  kitchen display board) and barcode-scanner *hardware* integration are not
  included; barcode *labels* (real Code 128, SVG/PDF) are included.
- UI language toggle: English / Roman Urdu / Urdu script (labels; data as
  entered; Urdu rendering depends on OS font). Dark/light mode included.
- GUI is functional tkinter, not PySide6 (not installed here; stdlib chosen
  so it runs anywhere offline). PDF is a minimal stdlib text PDF, not
  ReportLab layout. Excel export is real .xlsx via a stdlib zip/XML writer.
- Accounting is double-entry (chart of accounts, balanced journal enforced,
  ledger, trial balance; sales/purchases/expenses auto-post). It is still
  not audited bookkeeping; the operational balance sheet stays an estimate.
- No Windows .exe/installer binary in the zip - build on Windows with the
  included scripts (one command).
