
import csv, os, json
from .database import Database, now
class BusinessEngine:
    """Common engine shared by all business apps (Phase 2). Specialized modules store records via add_record."""
    def __init__(self,db_path,business_name="Business"):
        self.db=Database(db_path); self.name=business_name
    def add_customer(self,name,phone="",address=""):
        c=self.db.conn.execute("INSERT INTO customers(name,phone,address) VALUES(?,?,?)",(name,phone,address)); self.db.conn.commit(); return c.lastrowid
    def add_supplier(self,name,phone=""):
        c=self.db.conn.execute("INSERT INTO suppliers(name,phone) VALUES(?,?)",(name,phone)); self.db.conn.commit(); return c.lastrowid
    def add_product(self,name,category="",sku=None,purchase_price=0,sale_price=0,stock=0,min_stock=0,expiry=None):
        c=self.db.conn.execute("INSERT INTO products(name,category,sku,purchase_price,sale_price,stock,min_stock,expiry) VALUES(?,?,?,?,?,?,?,?)",(name,category,sku,purchase_price,sale_price,stock,min_stock,expiry)); self.db.conn.commit(); return c.lastrowid
    def add_record(self,module,title,data=None):
        c=self.db.conn.execute("INSERT INTO records(module,title,data,created_at) VALUES(?,?,?,?)",(module,title,json.dumps(data or {}),now())); self.db.conn.commit(); return c.lastrowid
    def list_records(self,module=None):
        q="SELECT * FROM records"+(" WHERE module=?" if module else "")
        return [dict(r) for r in self.db.conn.execute(q,(module,) if module else ())]
    def create_sale(self,items,customer_id=None,discount=0,tax=0,paid=0):
        total=0
        for pid,qty in items:
            p=self.db.conn.execute("SELECT * FROM products WHERE id=?",(pid,)).fetchone()
            if not p: raise ValueError(f"Product {pid} not found")
            if p["stock"]<qty: raise ValueError(f"Insufficient stock for {p['name']}")
            total+=qty*p["sale_price"]
        grand=total-discount+tax
        inv=f"INV-{now().replace(':','').replace('-','')}-{self.db.conn.execute('SELECT COUNT(*) FROM sales').fetchone()[0]+1}"
        cur=self.db.conn.execute("INSERT INTO sales(invoice_no,customer_id,total,discount,tax,paid,created_at) VALUES(?,?,?,?,?,?,?)",(inv,customer_id,grand,discount,tax,paid,now()))
        sid=cur.lastrowid
        for pid,qty in items:
            p=self.db.conn.execute("SELECT sale_price FROM products WHERE id=?",(pid,)).fetchone()
            self.db.conn.execute("INSERT INTO sale_items(sale_id,product_id,qty,price) VALUES(?,?,?,?)",(sid,pid,qty,p["sale_price"]))
            self.db.conn.execute("UPDATE products SET stock=stock-? WHERE id=?",(qty,pid))
        if customer_id and grand>paid:
            self.db.conn.execute("UPDATE customers SET balance=balance+? WHERE id=?",(grand-paid,customer_id))
        self.db.conn.commit(); self.db.audit("sale",inv)
        return {"sale_id":sid,"invoice_no":inv,"total":grand,"due":grand-paid}
    def create_purchase(self,items,supplier_id=None,paid=0):
        total=sum(qty*price for pid,qty,price in items)
        cur=self.db.conn.execute("INSERT INTO purchases(supplier_id,total,paid,created_at) VALUES(?,?,?,?)",(supplier_id,total,paid,now())); pid_=cur.lastrowid
        for prod,qty,price in items:
            self.db.conn.execute("INSERT INTO purchase_items(purchase_id,product_id,qty,price) VALUES(?,?,?,?)",(pid_,prod,qty,price))
            self.db.conn.execute("UPDATE products SET stock=stock+?,purchase_price=? WHERE id=?",(qty,price,prod))
        self.db.conn.commit(); return {"purchase_id":pid_,"total":total}
    def add_expense(self,title,amount):
        self.db.conn.execute("INSERT INTO expenses(title,amount,created_at) VALUES(?,?,?)",(title,amount,now())); self.db.conn.commit()
    def dashboard(self):
        q=lambda s:self.db.conn.execute(s).fetchone()[0] or 0
        return {"sales_total":q("SELECT SUM(total) FROM sales"),"purchases_total":q("SELECT SUM(total) FROM purchases"),
        "expenses_total":q("SELECT SUM(amount) FROM expenses"),"customers":q("SELECT COUNT(*) FROM customers"),
        "products":q("SELECT COUNT(*) FROM products"),"low_stock":q("SELECT COUNT(*) FROM products WHERE stock<=min_stock"),
        "receivables":q("SELECT SUM(balance) FROM customers"),
        "profit_estimate":q("SELECT SUM(total) FROM sales")-q("SELECT SUM(total) FROM purchases")-q("SELECT SUM(amount) FROM expenses")}
    def invoice_text(self,sale_id):
        s=self.db.conn.execute("SELECT * FROM sales WHERE id=?",(sale_id,)).fetchone()
        lines=[self.name,f"Invoice: {s['invoice_no']}",f"Date: {s['created_at']}","-"*40]
        for it in self.db.conn.execute("SELECT p.name,si.qty,si.price FROM sale_items si JOIN products p ON p.id=si.product_id WHERE si.sale_id=?",(sale_id,)):
            lines.append(f"{it[0]} x{it[1]} @ {it[2]} = {it[1]*it[2]}")
        lines+=["-"*40,f"Discount: {s['discount']}",f"Tax: {s['tax']}",f"Total: {s['total']}",f"Paid: {s['paid']}",f"Due: {s['total']-s['paid']}"]
        return "\n".join(lines)
    def export_csv(self,table,path):
        rows=self.db.conn.execute(f"SELECT * FROM {table}").fetchall()
        with open(path,"w",newline="") as f:
            w=csv.writer(f)
            if rows: w.writerow(rows[0].keys()); [w.writerow(list(r)) for r in rows]
        return path

# --- Phase 3/4 additions (attached to BusinessEngine) ---
def _pay_customer(self, customer_id, amount):
    if amount <= 0: raise ValueError("amount must be > 0")
    self.db.conn.execute("UPDATE customers SET balance=MAX(balance-?,0) WHERE id=?", (amount, customer_id))
    self.db.conn.commit(); self.db.audit("customer_payment", str(customer_id))
    return self.db.conn.execute("SELECT balance FROM customers WHERE id=?", (customer_id,)).fetchone()[0]
def _sales_return(self, sale_id):
    s = self.db.conn.execute("SELECT * FROM sales WHERE id=?", (sale_id,)).fetchone()
    if not s: raise ValueError("Sale not found")
    for it in self.db.conn.execute("SELECT product_id,qty FROM sale_items WHERE sale_id=?", (sale_id,)):
        self.db.conn.execute("UPDATE products SET stock=stock+? WHERE id=?", (it[1], it[0]))
    if s["customer_id"] and s["total"] > s["paid"]:
        self.db.conn.execute("UPDATE customers SET balance=MAX(balance-?,0) WHERE id=?",
                             (s["total"] - s["paid"], s["customer_id"]))
    self.db.conn.execute("DELETE FROM sale_items WHERE sale_id=?", (sale_id,))
    self.db.conn.execute("DELETE FROM sales WHERE id=?", (sale_id,))
    self.db.conn.commit(); self.db.audit("sales_return", s["invoice_no"])
    return {"returned_invoice": s["invoice_no"], "refund_due": s["paid"]}
def _add_employee(self, name, role="", salary=0):
    c = self.db.conn.execute("INSERT INTO employees(name,role,salary) VALUES(?,?,?)", (name, role, salary))
    self.db.conn.commit(); return c.lastrowid
def _payroll(self):
    rows = [dict(r) for r in self.db.conn.execute("SELECT * FROM employees ORDER BY id")]
    return {"employees": rows, "total_salary": round(sum(r["salary"] or 0 for r in rows), 2)}
BusinessEngine.pay_customer = _pay_customer
BusinessEngine.sales_return = _sales_return
BusinessEngine.add_employee = _add_employee
BusinessEngine.payroll = _payroll

# --- Gap completion: double-entry auto-posting + attendance ---
def _accounting(self):
    if not hasattr(self, "_acc"):
        from .accounting import Accounting
        self._acc = Accounting(self)
    return self._acc
BusinessEngine.accounting = property(_accounting)

_orig_sale = BusinessEngine.create_sale
def _sale_with_journal(self, items, customer_id=None, discount=0, tax=0, paid=0):
    cogs = 0
    for pid, qty in items:
        p = self.db.conn.execute("SELECT purchase_price FROM products WHERE id=?", (pid,)).fetchone()
        if p: cogs += qty * (p[0] or 0)
    result = _orig_sale(self, items, customer_id, discount, tax, paid)
    try:
        self.accounting.post_sale(result["total"], paid, cogs=cogs, memo=f"Sale {result['invoice_no']}")
    except Exception:
        pass  # zero-value sale etc.; operational sale already saved
    return result
BusinessEngine.create_sale = _sale_with_journal

_orig_purchase = BusinessEngine.create_purchase
def _purchase_with_journal(self, items, supplier_id=None, paid=0):
    result = _orig_purchase(self, items, supplier_id, paid)
    try: self.accounting.post_purchase(result["total"], paid, memo=f"Purchase #{result['purchase_id']}")
    except Exception: pass
    return result
BusinessEngine.create_purchase = _purchase_with_journal

_orig_expense = BusinessEngine.add_expense
def _expense_with_journal(self, title, amount):
    _orig_expense(self, title, amount)
    try: self.accounting.post_expense(amount, memo=title)
    except Exception: pass
BusinessEngine.add_expense = _expense_with_journal

ATTENDANCE_STATUSES = ("present", "absent", "leave", "half_day", "late")
def _mark_attendance(self, employee_id, att_date, status="present", check_in="", check_out="", note=""):
    import datetime as _dt
    if status not in ATTENDANCE_STATUSES:
        raise ValueError(f"status must be one of {ATTENDANCE_STATUSES}")
    _dt.date.fromisoformat(str(att_date)[:10])  # validate
    if not self.db.conn.execute("SELECT id FROM employees WHERE id=?", (employee_id,)).fetchone():
        raise ValueError(f"Employee {employee_id} not found")
    self.db.conn.execute(
        "INSERT INTO attendance(employee_id,att_date,status,check_in,check_out,note) VALUES(?,?,?,?,?,?) "
        "ON CONFLICT(employee_id,att_date) DO UPDATE SET status=excluded.status,"
        "check_in=excluded.check_in,check_out=excluded.check_out,note=excluded.note",
        (employee_id, str(att_date)[:10], status, check_in, check_out, note))
    self.db.conn.commit(); self.db.audit("attendance", f"{employee_id}:{att_date}:{status}")
    return {"employee_id": employee_id, "date": str(att_date)[:10], "status": status}
def _attendance_report(self, employee_id=None, month=None):
    """month: 'YYYY-MM' filter. Returns per-employee counts + present %."""
    q = ("SELECT e.id,e.name,a.status,COUNT(*) FROM employees e LEFT JOIN attendance a "
         "ON a.employee_id=e.id")
    args, cond = [], []
    if month: cond.append("a.att_date LIKE ?"); args.append(month + "%")
    if employee_id: cond.append("e.id=?"); args.append(employee_id)
    if cond: q += " WHERE " + " AND ".join(cond)
    q += " GROUP BY e.id,a.status ORDER BY e.id"
    per = {}
    for eid, name, status, n in self.db.conn.execute(q, args):
        d = per.setdefault(eid, {"employee_id": eid, "name": name, "present": 0, "absent": 0,
                                 "leave": 0, "half_day": 0, "late": 0, "total_days": 0})
        if status:
            d[status] = n; d["total_days"] += n
    for d in per.values():
        eff = d["present"] + d["late"] + 0.5 * d["half_day"]
        d["present_percent"] = round(eff / d["total_days"] * 100, 2) if d["total_days"] else 0.0
    return list(per.values())
def _payroll_with_attendance(self, month=None, working_days=26):
    """Salary pro-rated by attendance when attendance exists for the month."""
    att = {r["employee_id"]: r for r in self.attendance_report(month=month)}
    rows, total = [], 0.0
    for e in self.db.conn.execute("SELECT * FROM employees ORDER BY id"):
        a = att.get(e["id"])
        if a and a["total_days"]:
            eff = a["present"] + a["late"] + 0.5 * a["half_day"] + a["leave"]
            payable = round((e["salary"] or 0) * min(eff, working_days) / working_days, 2)
        else:
            payable = e["salary"] or 0
        rows.append({"employee_id": e["id"], "name": e["name"], "salary": e["salary"],
                     "payable": payable, "attendance": a})
        total += payable
    return {"employees": rows, "total_payable": round(total, 2), "month": month}
BusinessEngine.mark_attendance = _mark_attendance
BusinessEngine.attendance_report = _attendance_report
BusinessEngine.payroll_with_attendance = _payroll_with_attendance
