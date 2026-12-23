# Roadmap / Checklist - final
- [x] Phase 1: architecture, 78-app structure, core, auth, DB, backup, launcher
- [x] Phase 2: common modules (POS, inventory, customers, suppliers, accounting summary, CSV/invoice)
- [x] Phase 3: specialized workflows + calculators for all categories; per-app GUI; launcher search/favourites/recent
- [x] Phase 4: permissions, reports/PDF, returns, payroll; 37 tests passing (incl. all-78 smoke + GUI smoke)
- [x] Phase 5: PyInstaller spec, Inno Setup script, build_windows.bat, user manual, developer guide
- [ ] Windows .exe + installer binary - requires building on a Windows PC (scripts included, one command)
- [x] Gap completion: per-module GUI screens, English/Roman Urdu/Urdu toggle,
  dark/light mode, Code 128 barcode labels (SVG/PDF), .xlsx export (stdlib),
  double-entry journal/trial balance with auto-posting, employee attendance
- [ ] Future: PySide6 UI, visual tooth-chart/KDS, barcode-scanner hardware
