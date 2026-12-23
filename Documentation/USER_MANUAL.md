# User Manual — Complete Offline Business Software Suite v1.0.0

78 business applications (restaurants, pharmacy, school, gym, salon, jewellery,
tailor, hotel, courier, NGO and more). **Fully offline** — no internet needed
for login, billing, inventory, reports, printing or backup. Currency: PKR.

## Start
- Launcher: `python MainLauncher.py` — search, star favourites, double-click an
  app to open it. `python MainLauncher.py --list` lists all 78 apps.
- One app directly: `python BusinessSoftware/FoodAndHospitality/FastFood/app.py --gui`
- Windows: build the .exe once with `Installers\build_windows.bat` (see
  Developer Guide), then double-click `CompleteBusinessSoftwareSuite.exe`.

## Each app screen (tabs)
1. **Dashboard** — sales, purchases, expenses, receivables, low-stock and
   specialized-record alerts (overdue, expiring products).
2. **Customers** — add/list customers with balances.
3. **Inventory** — add/list products (name, sale price, stock). Low-stock and
   expiry alerts appear on the dashboard.
4. **POS / Sale** — enter Product ID, quantity, amount paid → invoice is shown;
   stock is deducted automatically; unpaid balance goes to the customer ledger.
5. **One tab per specialized module** — the business's own modules each get
   their own screen (e.g. Gym: Memberships; Pharmacy: Batches/Expiry;
   School: Fees/Attendance; FastFood: Kitchen Orders) with add-record form
   (title/amount/paid/due date), records list and status-change action.
   Statuses move forward only (kitchen: new → preparing → ready → served → paid).
6. **Accounting** — double-entry journal (add debit/credit lines, must
   balance), trial balance and journal view. Sales/purchases/expenses post
   automatically.
7. **Employees & Attendance** — add employees, mark present/absent/leave/
   half-day/late per day; attendance % shown; payroll can pro-rate by it.
8. **Reports** — summary + trial balance, Export PDF, Export Excel (.xlsx),
   Export CSV, Backup Database.
9. **Inventory → Barcode Label** — enter SKU, save a printable Code 128
   label sheet (PDF). Language (English/Roman Urdu/اردو) and Dark/Light
   mode toggles are in the top bar and are remembered per app.

## Data & backup
- Each app keeps its own SQLite database (`data.db` in the app folder).
- Use Reports → Backup Database regularly; keep a copy on USB. Restore is
  done by replacing `data.db` with the backup file while the app is closed
  (or via the Python API `engine.db.restore(path)`).
- Never enter real data into a demo copy you share publicly.

## Users & roles
Admin / Manager / Cashier / Employee roles exist in the engine
(`Core/permissions.py`); passwords are stored PBKDF2-hashed, never plain text.
Create the first admin via Python:
`Auth(engine.db).create_user("admin", "your-password", "admin")`.

## Printing
Invoices/reports export to PDF (Reports tab) and print on any local printer,
including 58mm/80mm thermal (invoice text layout) and A4.

## Honest limits
Accounting is double-entry with a balanced trial balance, but not audited;
the operational balance sheet remains an estimate.
Specialized modules share one workflow engine configured per business;
visual tools such as a drawn tooth chart or kitchen display board are not
included. See ARCHITECTURE.md.
