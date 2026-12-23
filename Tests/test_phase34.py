import os, sys, json, tempfile, unittest, datetime, glob
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from Core.engine import BusinessEngine
from Core.database import Auth
from Core import specialized as sp
from Core.specialized import SpecializedService
from Core.permissions import can, require, PermissionDenied, role_of
from Core.reports import Reports, text_to_pdf

class Base(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.e = BusinessEngine(os.path.join(self.dir, "t.db"), "Test")

class TestCalculators(unittest.TestCase):
    def test_recipe(self):
        r = sp.recipe_cost([(2, 100), (1, 50)], servings=5, margin_percent=100)
        self.assertEqual(r["total_cost"], 250); self.assertEqual(r["cost_per_serving"], 50)
        self.assertEqual(r["suggested_price"], 100)
        self.assertEqual(sp.food_cost_percent(50, 200), 25.0)
        self.assertEqual(sp.split_bill(1000, 4), 250)
    def test_expiry(self):
        today = datetime.date(2026, 12, 23)
        self.assertEqual(sp.expiry_status("2026-12-01", today)["status"], "expired")
        self.assertEqual(sp.expiry_status("2027-01-10", today)["status"], "expiring_soon")
        self.assertEqual(sp.expiry_status("2027-12-01", today)["status"], "ok")
        with self.assertRaises(ValueError): sp.expiry_status("bad-date")
        a = sp.batch_alerts([{"name": "A", "expiry": "2026-01-01", "stock": 5},
                             {"name": "B", "expiry": "2027-01-05", "stock": 5}], today)
        self.assertEqual(len(a["expired"]), 1); self.assertEqual(len(a["expiring_soon"]), 1)
    def test_school(self):
        self.assertEqual(sp.fee_status(10000, 4000)["balance"], 6000)
        self.assertEqual(sp.fee_status(10000, 10000)["status"], "paid")
        self.assertEqual(sp.fee_status(10000, 0, "2026-01-01", datetime.date(2026, 12, 23))["status"], "overdue")
        with self.assertRaises(ValueError): sp.fee_status(100, 200)
        self.assertEqual(sp.attendance_percent(18, 20), 90.0)
        self.assertEqual(sp.grade(85, 100)["grade"], "A")
        self.assertEqual(sp.grade(30, 100)["pass"], False)
        self.assertEqual(sp.mcq_score(["a", "b", "c"], ["a", "x", "c"])["score"], 2)
    def test_gym_salon(self):
        today = datetime.date(2026, 12, 23)
        m = sp.membership_status("2026-12-01", 1, today)
        self.assertEqual(m["expiry_date"], "2027-01-01"); self.assertEqual(m["status"], "active")
        self.assertEqual(sp.membership_status("2026-01-01", 1, today)["status"], "expired")
        self.assertEqual(sp.commission(10000, 15), 1500)
    def test_jewellery_fabric_area(self):
        j = sp.jewellery_value(10, 20000, making_percent=10, karat=24)
        self.assertEqual(j["metal_value"], 200000); self.assertEqual(j["total"], 220000)
        with self.assertRaises(ValueError): sp.jewellery_value(1, 100, karat=30)
        self.assertEqual(sp.fabric_sale(50, 5, 800, 0.5)["remaining_m"], 44.5)
        with self.assertRaises(ValueError): sp.fabric_sale(10, 20, 100)
        self.assertEqual(sp.area_sale(10, 10, 500)["amount"], 50000)
    def test_hotel_courier_rental(self):
        h = sp.hotel_bill("2026-12-23", "2026-12-26", 8000, extras=1000, advance=5000)
        self.assertEqual(h["nights"], 3); self.assertEqual(h["balance"], 20000)
        with self.assertRaises(ValueError): sp.hotel_bill("2026-12-26", "2026-12-23", 8000)
        self.assertEqual(sp.occupancy_percent(15, 20), 75.0)
        c = sp.courier_bill(3, 300, 100, cod_amount=5000, cod_percent=2)
        self.assertEqual(c["delivery_charge"], 500); self.assertEqual(c["collect_from_receiver"], 5600)
        self.assertEqual(sp.rental_bill(2, 5000, deposit=20000, damage=2000)["refundable"], 18000)
    def test_imei_repair(self):
        self.assertTrue(sp.validate_imei("490154203237518")["valid"])  # known Luhn-valid sample
        self.assertFalse(sp.validate_imei("12345")["valid"])
        self.assertFalse(sp.validate_imei("490154203237519")["valid"])
        r = sp.repair_estimate([("Screen", 1, 8000), ("Battery", 1, 2000)], labour=1000, advance=3000)
        self.assertEqual(r["total"], 11000); self.assertEqual(r["balance"], 8000)
    def test_property_ngo_manufacturing(self):
        self.assertEqual(sp.real_estate_commission(10000000, 2)["commission"], 200000)
        self.assertEqual(sp.project_costing([("Cement", 100, 1000)], labour=50000)["cost"], 150000)
        self.assertEqual(sp.bom_cost([("Flour", 1, 100), ("Sugar", 0.5, 200)])["cost_per_unit"], 200)
        self.assertEqual(sp.production_yield(100, 85)["yield_percent"], 85.0)
        d = sp.donation_summary([{"amount": 1000, "restricted": True, "fund": "Zakat"},
                                 {"amount": 500, "fund": "General"}])
        self.assertEqual(d["total"], 1500); self.assertEqual(d["restricted"], 1000)
        self.assertEqual(sp.bottle_deposit(10, 7, 500)["pending_bottles"], 3)
        self.assertEqual(sp.milk_egg_production([("2026-12-22", 20), ("2026-12-23", 30)])["average"], 25)
        self.assertEqual(sp.lab_result_flag(200, 70, 140), "high")
        self.assertEqual(sp.token_queue([{"token": 3, "status": "booked"}, {"token": 2, "status": "booked"}])["next_token"], 2)
        self.assertEqual(sp.solar_quote(10, 550, 30000, 200000, 50000)["capacity_kw"], 5.5)
        self.assertEqual(sp.event_quote(100, 1500, advance=50000)["balance"], 100000)
        self.assertFalse(sp.credit_check(9000, 10000, 2000)["allowed"])
        self.assertEqual(sp.wholesale_price(1000, 20)["unit_price"], 800)
        self.assertFalse(sp.measurements_valid({"chest": 40}, ["chest", "length"])["valid"])

class TestSpecializedService(Base):
    def svc(self, app="Gym", cat="OtherBusinesses", mods=None):
        return SpecializedService(self.e, app, cat, mods or ["Memberships", "Plans", "Renewals"])
    def test_create_transition_summary(self):
        s = self.svc()
        rid = s.create("Memberships", "Ali - Monthly", amount=5000, paid=5000)
        self.assertEqual(s.get(rid)["status"], "active")
        s.transition(rid, "expiring"); s.transition(rid, "expired"); s.transition(rid, "renewed")
        with self.assertRaises(ValueError): s.transition(rid, "active")  # backward
        self.assertEqual(s.summary()["total_records"], 1)
    def test_validation(self):
        s = self.svc()
        with self.assertRaises(ValueError): s.create("Nope", "x")
        with self.assertRaises(ValueError): s.create("Memberships", "x", amount=100, paid=200)
        with self.assertRaises(ValueError): s.create("Memberships", "x", status="bogus")
        with self.assertRaises(ValueError): s.calculate("jewellery_value", 1, 100)
        self.assertIn("membership_status", s.calculators())
    def test_imei_hook_and_alerts(self):
        s = SpecializedService(self.e, "MobileRepair", "RepairAndServices", ["Tickets", "IMEI", "Status"])
        with self.assertRaises(ValueError):
            s.create("Tickets", "Phone", data={"imei": "123"})
        rid = s.create("Tickets", "Phone", amount=5000, due_date="2020-01-01",
                       data={"imei": "490154203237518"})
        self.assertEqual(s.get(rid)["status"], "received")
        self.assertEqual(len(s.alerts()["overdue"]), 1)
    def test_kitchen_flow(self):
        s = SpecializedService(self.e, "FastFood", "FoodAndHospitality", ["Kitchen Orders", "Menu"])
        rid = s.create("Kitchen Orders", "Burger x2", amount=1000)
        for st in ["preparing", "ready", "served", "paid"]:
            s.transition(rid, st)
        self.assertEqual(s.get(rid)["status"], "paid")

class TestPermissions(Base):
    def test_roles(self):
        self.assertTrue(can("admin", "anything"))
        self.assertTrue(can("manager", "reports"))
        self.assertTrue(can("cashier", "pos"))
        self.assertFalse(can("cashier", "backup"))
        self.assertFalse(can("employee", "pos"))
        with self.assertRaises(PermissionDenied): require("employee", "reports")
    def test_role_of(self):
        a = Auth(self.e.db); a.create_user("mgr", "secret123", role="manager")
        self.assertEqual(role_of(self.e.db, "mgr"), "manager")
        self.assertIsNone(role_of(self.e.db, "ghost"))

class TestReports(Base):
    def setUp(self):
        super().setUp()
        pid = self.e.add_product("Burger", sale_price=500, purchase_price=300, stock=10, sku="B1")
        cid = self.e.add_customer("Ali")
        self.sale = self.e.create_sale([(pid, 2)], customer_id=cid, paid=600)
        self.e.add_expense("Rent", 200)
        self.r = Reports(self.e)
    def test_profit_loss(self):
        pl = self.r.profit_loss()
        self.assertEqual(pl["sales"], 1000); self.assertEqual(pl["cogs"], 600)
        self.assertEqual(pl["net_profit"], 200)
    def test_ledger_valuation_balance(self):
        led = self.r.customer_ledger(1)
        self.assertEqual(led["balance"], 400)
        self.assertEqual(self.r.inventory_valuation()["total_at_cost"], 2400)
        self.assertIn("assets", self.r.balance_sheet())
        self.assertEqual(self.r.daily()["sales_count"], 1)
    def test_pdf_and_csv(self):
        pdf = os.path.join(self.dir, "r.pdf"); self.r.export_pdf(pdf)
        self.assertTrue(open(pdf, "rb").read(8).startswith(b"%PDF-1.4"))
        inv = os.path.join(self.dir, "i.pdf"); self.r.export_invoice_pdf(self.sale["sale_id"], inv)
        self.assertGreater(os.path.getsize(inv), 300)
        csvp = os.path.join(self.dir, "c.csv"); self.r.export_csv("customers", csvp)
        self.assertIn("Ali", open(csvp).read())
        with self.assertRaises(ValueError): self.r.export_csv("users", csvp)  # passwords never exported
    def test_return_and_payment_payroll(self):
        self.assertEqual(self.e.pay_customer(1, 400), 0)
        ret = self.e.sales_return(self.sale["sale_id"])
        self.assertEqual(ret["refund_due"], 600)
        stock = self.e.db.conn.execute("SELECT stock FROM products").fetchone()[0]
        self.assertEqual(stock, 10)
        self.e.add_employee("Ahmed", "Cashier", 60000); self.e.add_employee("Sara", "Manager", 90000)
        self.assertEqual(self.e.payroll()["total_salary"], 150000)

class TestAllApps(unittest.TestCase):
    def test_all_78_apps_load_and_work(self):
        root = os.path.join(os.path.dirname(__file__), "..")
        reg = json.load(open(os.path.join(root, "Core", "registry.json")))
        self.assertEqual(len(reg), 78)
        tmp = tempfile.mkdtemp()
        for name, info in reg.items():
            cfg_path = os.path.join(root, "BusinessSoftware", info["category"], name, "config.json")
            cfg = json.load(open(cfg_path))
            self.assertEqual(cfg["name"], name)
            self.assertTrue(os.path.exists(os.path.join(os.path.dirname(cfg_path), "app.py")))
            e = BusinessEngine(os.path.join(tmp, name + ".db"), name)
            s = SpecializedService(e, name, info["category"], cfg["specialized_modules"])
            rid = s.create(cfg["specialized_modules"][0], "Smoke test", amount=100, paid=50)
            self.assertEqual(s.get(rid)["balance"], 50)
            self.assertTrue(s.calculators(), name)
            e.db.conn.close()
    def test_gui_module_imports_headless(self):
        import Core.gui as gui
        self.assertTrue(callable(gui.run_gui))
    def test_launcher_search(self):
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
        import MainLauncher
        self.assertIn("Pharmacy", MainLauncher.search("pharmacy"))
        self.assertIn("Gym", MainLauncher.search("memberships"))
        self.assertEqual(len(MainLauncher.REG), 78)

if __name__ == "__main__":
    unittest.main()
