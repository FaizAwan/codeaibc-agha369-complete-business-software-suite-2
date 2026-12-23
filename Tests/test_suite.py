
import os, sys, tempfile, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__),".."))
from Core.database import Database, Auth
from Core.engine import BusinessEngine
class T(unittest.TestCase):
    def setUp(self):
        self.dir=tempfile.mkdtemp(); self.db=os.path.join(self.dir,"t.db"); self.e=BusinessEngine(self.db,"TestShop")
    def test_auth(self):
        a=Auth(self.e.db); a.create_user("admin","secret123"); self.assertTrue(a.verify("admin","secret123")); self.assertFalse(a.verify("admin","wrong"))
    def test_sale_inventory(self):
        pid=self.e.add_product("Burger",sale_price=500,purchase_price=300,stock=10,sku="B1")
        cid=self.e.add_customer("Ali","0300")
        s=self.e.create_sale([(pid,2)],customer_id=cid,paid=600)
        self.assertEqual(s["total"],1000); self.assertEqual(s["due"],400)
        stock=self.e.db.conn.execute("SELECT stock FROM products WHERE id=?",(pid,)).fetchone()[0]; self.assertEqual(stock,8)
        self.assertIn("INV-",self.e.invoice_text(s["sale_id"]))
    def test_insufficient_stock(self):
        pid=self.e.add_product("X",sale_price=10,stock=1)
        with self.assertRaises(ValueError): self.e.create_sale([(pid,5)])
    def test_purchase_expense_dashboard(self):
        pid=self.e.add_product("Rice",sale_price=200,stock=0)
        self.e.create_purchase([(pid,10,100)]); self.e.add_expense("Rent",5000)
        d=self.e.dashboard(); self.assertEqual(d["purchases_total"],1000); self.assertEqual(d["expenses_total"],5000)
    def test_backup_restore(self):
        self.e.add_customer("Sara"); bak=os.path.join(self.dir,"bak.db"); self.e.db.backup(bak)
        self.e.add_customer("Extra"); self.e.db.restore(bak)
        n=self.e.db.conn.execute("SELECT COUNT(*) FROM customers").fetchone()[0]; self.assertEqual(n,1)
    def test_specialized_record(self):
        self.e.add_record("Appointments","Token 1",{"patient":"Ali"})
        self.assertEqual(len(self.e.list_records("Appointments")),1)
if __name__=="__main__": unittest.main()
