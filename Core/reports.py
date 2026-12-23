"""Reports + offline PDF generation (stdlib only, no ReportLab needed).

The PDF writer emits a minimal valid PDF 1.4 text document -- enough for
invoices/reports to open/print anywhere offline. It is not a layout engine.
"""
import csv, os, datetime

def _esc(s):
    return str(s).replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")

def text_to_pdf(text, path, title="Report"):
    lines = []
    for raw in str(text).splitlines():
        while len(raw) > 95:
            lines.append(raw[:95]); raw = raw[95:]
        lines.append(raw)
    pages = [lines[i:i+48] for i in range(0, max(len(lines), 1), 48)]
    objects, offsets = [], []
    def obj(body):
        objects.append(body if isinstance(body, bytes) else body.encode("latin-1", "replace"))
        return len(objects)
    font = obj("<< /Type /Font /Subtype /Type1 /BaseFont /Courier >>")
    page_ids = []
    for page in pages:
        content = ["BT /F1 10 Tf 40 800 Td 14 TL"]
        for ln in page:
            content.append(f"({_esc(ln)}) Tj T*")
        content.append("ET")
        stream = "\n".join(content).encode("latin-1", "replace")
        cid = obj(b"<< /Length %d >>\nstream\n" % len(stream) + stream + b"\nendstream")
        pid = obj(f"<< /Type /Page /Parent PAGES /MediaBox [0 0 595 842] "
                  f"/Resources << /Font << /F1 {font} 0 R >> >> /Contents {cid} 0 R >>")
        page_ids.append(pid)
    pages_id = obj("<< /Type /Pages /Kids [%s] /Count %d >>" %
                   (" ".join(f"{p} 0 R" for p in page_ids), len(page_ids)))
    catalog = obj(f"<< /Type /Catalog /Pages {pages_id} 0 R >>")
    out = bytearray(b"%PDF-1.4\n")
    for i, body in enumerate(objects, 1):
        offsets.append(len(out))
        body = body.replace(b"PAGES", f"{pages_id} 0 R".encode())
        out += f"{i} 0 obj\n".encode() + body + b"\nendobj\n"
    xref = len(out)
    out += f"xref\n0 {len(objects)+1}\n0000000000 65535 f \n".encode()
    for off in offsets:
        out += f"{off:010d} 00000 n \n".encode()
    out += (f"trailer\n<< /Size {len(objects)+1} /Root {catalog} 0 R >>\n"
            f"startxref\n{xref}\n%%EOF\n").encode()
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "wb") as f:
        f.write(bytes(out))
    return path

class Reports:
    def __init__(self, engine):
        self.e, self.db = engine, engine.db
    def _sum(self, sql, args=()):
        return self.db.conn.execute(sql, args).fetchone()[0] or 0
    def daily(self, date=None):
        date = date or datetime.date.today().isoformat()
        like = date + "%"
        return {"date": date,
                "sales": self._sum("SELECT SUM(total) FROM sales WHERE created_at LIKE ?", (like,)),
                "sales_count": self._sum("SELECT COUNT(*) FROM sales WHERE created_at LIKE ?", (like,)),
                "purchases": self._sum("SELECT SUM(total) FROM purchases WHERE created_at LIKE ?", (like,)),
                "expenses": self._sum("SELECT SUM(amount) FROM expenses WHERE created_at LIKE ?", (like,))}
    def profit_loss(self):
        sales = self._sum("SELECT SUM(total) FROM sales")
        cogs = self._sum("""SELECT SUM(si.qty*p.purchase_price) FROM sale_items si
                            JOIN products p ON p.id=si.product_id""")
        expenses = self._sum("SELECT SUM(amount) FROM expenses")
        return {"sales": sales, "cogs": cogs, "gross_profit": round(sales - cogs, 2),
                "expenses": expenses, "net_profit": round(sales - cogs - expenses, 2)}
    def inventory_valuation(self):
        rows = [dict(r) for r in self.db.conn.execute("SELECT * FROM products ORDER BY name")]
        total_cost = sum(r["stock"] * (r["purchase_price"] or 0) for r in rows)
        total_sale = sum(r["stock"] * (r["sale_price"] or 0) for r in rows)
        return {"items": rows, "total_at_cost": round(total_cost, 2),
                "total_at_sale_price": round(total_sale, 2),
                "low_stock": [r for r in rows if r["stock"] <= r["min_stock"]]}
    def customer_ledger(self, customer_id):
        c = self.db.conn.execute("SELECT * FROM customers WHERE id=?", (customer_id,)).fetchone()
        if not c: raise ValueError("Customer not found")
        sales = [dict(r) for r in self.db.conn.execute(
            "SELECT * FROM sales WHERE customer_id=? ORDER BY id", (customer_id,))]
        return {"customer": dict(c), "sales": sales,
                "total_billed": round(sum(s["total"] for s in sales), 2),
                "total_paid": round(sum(s["paid"] for s in sales), 2),
                "balance": c["balance"]}
    def balance_sheet(self):
        inv = self.inventory_valuation()["total_at_cost"]
        receivables = self._sum("SELECT SUM(balance) FROM customers")
        payables = self._sum("SELECT SUM(total-paid) FROM purchases")
        cash = (self._sum("SELECT SUM(paid) FROM sales") - self._sum("SELECT SUM(paid) FROM purchases")
                - self._sum("SELECT SUM(amount) FROM expenses"))
        assets = round(inv + receivables + max(cash, 0), 2)
        return {"inventory": inv, "receivables": receivables, "cash_estimate": round(cash, 2),
                "payables": round(payables, 2), "assets": assets,
                "equity_estimate": round(assets - payables, 2),
                "note": "Estimate from operational tables; not audited double-entry accounting."}
    def summary_text(self):
        d, pl, bs = self.e.dashboard(), self.profit_loss(), self.balance_sheet()
        lines = [f"{self.e.name} - Business Report", f"Generated: {datetime.datetime.now():%Y-%m-%d %H:%M}", "-"*50]
        for k, v in d.items(): lines.append(f"{k}: {v}")
        lines += ["-"*50, "Profit & Loss"] + [f"{k}: {v}" for k, v in pl.items()]
        lines += ["-"*50, "Balance Sheet (estimate)"] + [f"{k}: {v}" for k, v in bs.items()]
        return "\n".join(lines)
    def export_pdf(self, path):
        return text_to_pdf(self.summary_text(), path, f"{self.e.name} Report")
    def export_invoice_pdf(self, sale_id, path):
        return text_to_pdf(self.e.invoice_text(sale_id), path, "Invoice")
    def export_csv(self, table, path):
        allowed = {"customers", "suppliers", "products", "sales", "purchases", "expenses", "spec_records"}
        if table not in allowed:
            raise ValueError(f"Table '{table}' not exportable; allowed: {sorted(allowed)}")
        return self.e.export_csv(table, path)

# --- Gap completion: Excel .xlsx export (stdlib writer) ---
def _export_xlsx(self, path):
    from .xlsx import write_xlsx
    d, pl = self.e.dashboard(), self.profit_loss()
    sheets = {
        "Summary": [["Metric", "Value"]] + [[k, v] for k, v in d.items()],
        "ProfitLoss": [["Item", "Amount"]] + [[k, v] for k, v in pl.items()],
    }
    for table in ("customers", "products", "sales", "purchases", "expenses"):
        rows = self.db.conn.execute(f"SELECT * FROM {table}").fetchall()
        if rows:
            sheets[table.title()] = [list(rows[0].keys())] + [list(r) for r in rows]
        else:
            sheets[table.title()] = [["(no records)"]]
    try:
        tb = self.e.accounting.trial_balance()
        sheets["TrialBalance"] = [["Code", "Account", "Type", "Debit", "Credit"]] + \
            [[r["code"], r["name"], r["type"], r["debit"], r["credit"]] for r in tb["rows"]] + \
            [["", "TOTAL", "", tb["total_debit"], tb["total_credit"]]]
    except Exception:
        pass
    return write_xlsx(path, sheets)
Reports.export_xlsx = _export_xlsx
