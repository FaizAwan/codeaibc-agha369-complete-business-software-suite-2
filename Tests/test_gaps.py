import os, sys, tempfile, unittest, zipfile
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from Core.engine import BusinessEngine
from Core.reports import Reports
from Core import barcode, i18n
from Core.xlsx import write_xlsx

class Gaps(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.e = BusinessEngine(os.path.join(self.dir, "t.db"), "TestShop")

    # barcode
    def test_barcode_checksum_and_modules(self):
        vals = barcode.encode_values("HELLO")
        self.assertEqual(vals[0], 104); self.assertEqual(vals[-1], 106)
        expect = (104 + sum((i + 1) * v for i, v in enumerate(vals[1:-2]))) % 103
        self.assertEqual(vals[-2], expect)
        mods = barcode.modules("HELLO")
        self.assertTrue(mods.startswith("0" * 10) and mods.endswith("0" * 10))
        self.assertTrue(set(mods) <= {"0", "1"})
        with self.assertRaises(ValueError): barcode.encode_values("")
        with self.assertRaises(ValueError): barcode.encode_values("اردو")
    def test_barcode_svg_pdf(self):
        svg = os.path.join(self.dir, "b.svg"); barcode.save_svg("SKU-1", svg, "Burger", 500)
        self.assertIn("<svg", open(svg).read())
        pdf = os.path.join(self.dir, "b.pdf"); barcode.pdf_label("SKU-1", pdf, "Burger", 500, copies=6)
        self.assertTrue(open(pdf, "rb").read().startswith(b"%PDF-1.4"))

    # i18n
    def test_i18n_all_languages(self):
        for key in i18n.all_keys():
            for lang in i18n.LANGUAGES:
                self.assertTrue(i18n.t(key, lang), f"{key}/{lang}")
        self.assertEqual(i18n.t("customers", "roman"), "Gahak")
        self.assertNotEqual(i18n.t("customers", "ur"), "Customers")
        self.assertEqual(i18n.t("customers", "xx"), "Customers")  # fallback
        self.assertEqual(i18n.t("unknown_key"), "unknown_key")

    # xlsx
    def test_xlsx_structure(self):
        path = os.path.join(self.dir, "r.xlsx")
        write_xlsx(path, {"Sales": [["Item", "Qty", "Amount"], ["Burger", 2, 1000.5], ["چائے", 1, None]],
                          "Bad/Name:[]": [["x"]]})
        z = zipfile.ZipFile(path)
        names = z.namelist()
        for n in ("[Content_Types].xml", "xl/workbook.xml", "xl/worksheets/sheet1.xml",
                  "xl/worksheets/sheet2.xml"):
            self.assertIn(n, names)
        sheet = z.read("xl/worksheets/sheet1.xml").decode()
        self.assertIn("Burger", sheet); self.assertIn("<v>1000.5</v>", sheet)
        self.assertIn("چائے", sheet)
        import xml.etree.ElementTree as ET
        for n in names: ET.fromstring(z.read(n))  # all XML well-formed
    def test_reports_xlsx(self):
        pid = self.e.add_product("Burger", sale_price=500, purchase_price=300, stock=5, sku="B1")
        self.e.create_sale([(pid, 1)], paid=500)
        path = Reports(self.e).export_xlsx(os.path.join(self.dir, "rep.xlsx"))
        z = zipfile.ZipFile(path)
        self.assertIn("xl/worksheets/sheet1.xml", z.namelist())
        wb = z.read("xl/workbook.xml").decode()
        self.assertIn("TrialBalance", wb); self.assertIn("Summary", wb)

    # double-entry accounting
    def test_journal_must_balance(self):
        acc = self.e.accounting
        with self.assertRaises(ValueError):
            acc.post([("1000", 100, 0), ("4000", 0, 90)], "bad")
        with self.assertRaises(ValueError):
            acc.post([("1000", 100, 100), ("4000", 0, 100)], "both sides")
        eid = acc.post([("1000", 100, 0), ("3000", 0, 100)], "capital")
        self.assertTrue(eid)
        self.assertTrue(acc.trial_balance()["balanced"])
    def test_auto_posting_trial_balance(self):
        pid = self.e.add_product("Burger", sale_price=500, purchase_price=300, stock=0, sku="B1")
        self.e.create_purchase([(pid, 10, 300)], paid=2000)
        cid = self.e.add_customer("Ali")
        self.e.create_sale([(pid, 2)], customer_id=cid, paid=600)
        self.e.add_expense("Rent", 500)
        tb = self.e.accounting.trial_balance()
        self.assertTrue(tb["balanced"], tb)
        rows = {r["code"]: r for r in tb["rows"]}
        self.assertEqual(rows["4000"]["credit"], 1000)       # sales revenue
        self.assertEqual(rows["5000"]["debit"], 600)         # COGS
        self.assertEqual(rows["1100"]["debit"], 400)         # receivable
        self.assertEqual(rows["2000"]["credit"], 1000)       # payable 3000-2000
        led = self.e.accounting.ledger("1000")
        self.assertEqual(led["balance"], 600 - 2000 - 500)   # cash
        self.assertIn("Balanced: True", self.e.accounting.trial_balance_text())

    # attendance
    def test_attendance_and_payroll(self):
        eid = self.e.add_employee("Ahmed", "Cashier", 26000)
        self.e.mark_attendance(eid, "2026-12-01", "present")
        self.e.mark_attendance(eid, "2026-12-02", "absent")
        self.e.mark_attendance(eid, "2026-12-02", "present")  # upsert same day
        self.e.mark_attendance(eid, "2026-12-03", "half_day")
        rep = self.e.attendance_report(month="2026-12")[0]
        self.assertEqual(rep["present"], 2); self.assertEqual(rep["absent"], 0)
        self.assertEqual(rep["total_days"], 3)
        self.assertAlmostEqual(rep["present_percent"], 83.33, places=1)
        pay = self.e.payroll_with_attendance(month="2026-12", working_days=26)
        self.assertEqual(pay["employees"][0]["payable"], round(26000 * 2.5 / 26, 2))
        with self.assertRaises(ValueError): self.e.mark_attendance(eid, "2026-12-04", "sick")
        with self.assertRaises(ValueError): self.e.mark_attendance(999, "2026-12-04", "present")
        with self.assertRaises(ValueError): self.e.mark_attendance(eid, "not-a-date", "present")

    # GUI structure: every app module gets a screen; lang/theme persist
    def test_gui_source_has_module_tabs_and_toggles(self):
        src = open(os.path.join(os.path.dirname(__file__), "..", "Core", "gui.py")).read()
        self.assertIn('for module in config["specialized_modules"]', src)
        self.assertIn("ui_language", src); self.assertIn("ui_theme", src)
        self.assertIn("dark_mode", src); self.assertIn("trial_balance", src)
        self.assertIn("mark_attendance", src); self.assertIn("export_xlsx", src)
        self.assertIn("barcode_label", src)
    def test_settings_persist_language_theme(self):
        self.e.db.set_setting("ui_language", "roman")
        self.e.db.set_setting("ui_theme", "dark")
        e2 = BusinessEngine(os.path.join(self.dir, "t.db"), "TestShop")
        self.assertEqual(e2.db.get_setting("ui_language"), "roman")
        self.assertEqual(e2.db.get_setting("ui_theme"), "dark")

if __name__ == "__main__":
    unittest.main()
