# Complete Offline Business Software Suite v1.0.0

78 offline business applications in 9 categories. Python 3.10+ stdlib only
(sqlite3 + tkinter) - no internet, no cloud, no CDN. Currency PKR.

## Run
- Launcher (search/favourites/recent): `python MainLauncher.py`
- List/search: `python MainLauncher.py --list` / `--search pharmacy`
- One app GUI: `python BusinessSoftware/HealthAndMedical/Pharmacy/app.py --gui`
- Tests: `python -m unittest discover Tests`  (37 tests)

## What each app has
Dashboard, customers, suppliers, inventory (low-stock/expiry alerts), POS
sales + invoice + returns, purchases, expenses, employees/payroll,
role-based permissions, audit log, backup/restore, CSV + PDF + Excel (.xlsx) reports,
barcode (Code 128) labels, double-entry journal/trial balance (sales/purchases/
expenses auto-post), employee attendance + attendance-based payroll,
English/Roman Urdu/Urdu-script language toggle and dark/light mode,
one GUI tab per specialized module (own form + status actions) with
status workflows + business calculators
(recipe costing, pharmacy expiry, school fees/marks, gym membership expiry,
jewellery valuation, tailor orders, hotel billing, courier COD, NGO funds...).

## Windows exe / installer
Build ON WINDOWS: `Installers\build_windows.bat` (PyInstaller spec +
Inno Setup script included). PyInstaller cannot cross-compile from Linux,
so no .exe is bundled in this zip.

Docs: Documentation/USER_MANUAL.md, Documentation/DEVELOPER_GUIDE.md
Honest status/limits: ARCHITECTURE.md, ROADMAP.md
