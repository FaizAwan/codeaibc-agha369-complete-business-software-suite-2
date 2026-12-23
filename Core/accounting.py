"""Double-entry accounting: chart of accounts, journal, ledger, trial balance.

Every journal entry must balance (total debit == total credit) or it is
rejected and nothing is written. Sales/purchases/expenses can be posted
automatically via post_sale/post_purchase/post_expense (engine hooks call
these), so the trial balance always ties to operational data.
"""
import datetime
from .database import now

CHART = [  # code, name, type (asset/liability/equity/income/expense)
    ("1000", "Cash", "asset"), ("1010", "Bank", "asset"),
    ("1100", "Accounts Receivable", "asset"), ("1200", "Inventory", "asset"),
    ("2000", "Accounts Payable", "liability"), ("2100", "Tax Payable", "liability"),
    ("3000", "Owner Capital", "equity"), ("3100", "Retained Earnings", "equity"),
    ("4000", "Sales Revenue", "income"), ("4100", "Other Income", "income"),
    ("5000", "Cost of Goods Sold", "expense"), ("5100", "Operating Expenses", "expense"),
    ("5200", "Salaries Expense", "expense"),
]
DEBIT_NORMAL = {"asset", "expense"}

class Accounting:
    def __init__(self, engine_or_db):
        self.db = getattr(engine_or_db, "db", engine_or_db)
        self.seed_chart()

    def seed_chart(self):
        for code, name, typ in CHART:
            self.db.conn.execute("INSERT OR IGNORE INTO accounts(code,name,type) VALUES(?,?,?)",
                                 (code, name, typ))
        self.db.conn.commit()

    def add_account(self, code, name, typ):
        if typ not in ("asset", "liability", "equity", "income", "expense"):
            raise ValueError(f"bad account type {typ}")
        c = self.db.conn.execute("INSERT INTO accounts(code,name,type) VALUES(?,?,?)", (code, name, typ))
        self.db.conn.commit(); return c.lastrowid

    def account_id(self, code_or_name):
        r = self.db.conn.execute("SELECT id FROM accounts WHERE code=? OR name=?",
                                 (str(code_or_name), str(code_or_name))).fetchone()
        if not r: raise ValueError(f"Account not found: {code_or_name}")
        return r[0]

    def post(self, lines, memo="", entry_date=None, source="manual"):
        """lines: [(account_code_or_name, debit, credit), ...]. Must balance."""
        if len(lines) < 2:
            raise ValueError("journal entry needs at least 2 lines")
        norm, td, tc = [], 0.0, 0.0
        for acc, debit, credit in lines:
            debit, credit = float(debit or 0), float(credit or 0)
            if debit < 0 or credit < 0: raise ValueError("debit/credit cannot be negative")
            if debit and credit: raise ValueError("a line cannot have both debit and credit")
            if not debit and not credit: raise ValueError("a line cannot be zero")
            norm.append((self.account_id(acc), debit, credit)); td += debit; tc += credit
        if round(td, 2) != round(tc, 2):
            raise ValueError(f"Entry does not balance: debit {td:.2f} != credit {tc:.2f}")
        entry_date = entry_date or datetime.date.today().isoformat()
        cur = self.db.conn.execute(
            "INSERT INTO journal_entries(entry_date,memo,source,created_at) VALUES(?,?,?,?)",
            (entry_date, memo, source, now()))
        eid = cur.lastrowid
        for aid, debit, credit in norm:
            self.db.conn.execute("INSERT INTO journal_lines(entry_id,account_id,debit,credit) VALUES(?,?,?,?)",
                                 (eid, aid, debit, credit))
        self.db.conn.commit(); self.db.audit("journal_post", f"{eid}:{memo}")
        return eid

    # --- automatic postings from operations ---
    def post_sale(self, total, paid, cogs=0, memo="Sale"):
        lines = []
        if paid: lines.append(("1000", paid, 0))
        if total - paid > 0: lines.append(("1100", total - paid, 0))
        lines.append(("4000", 0, total))
        eid = self.post(lines, memo, source="sale")
        if cogs:
            self.post([("5000", cogs, 0), ("1200", 0, cogs)], memo + " COGS", source="sale_cogs")
        return eid

    def post_purchase(self, total, paid, memo="Purchase"):
        lines = [("1200", total, 0)]
        if paid: lines.append(("1000", 0, paid))
        if total - paid > 0: lines.append(("2000", 0, total - paid))
        return self.post(lines, memo, source="purchase")

    def post_expense(self, amount, memo="Expense", account="5100"):
        return self.post([(account, amount, 0), ("1000", 0, amount)], memo, source="expense")

    def post_salary(self, amount, memo="Salaries"):
        return self.post_expense(amount, memo, account="5200")

    # --- reports ---
    def ledger(self, code_or_name):
        aid = self.account_id(code_or_name)
        acc = dict(self.db.conn.execute("SELECT * FROM accounts WHERE id=?", (aid,)).fetchone())
        rows, bal = [], 0.0
        for r in self.db.conn.execute(
                """SELECT je.entry_date,je.memo,jl.debit,jl.credit FROM journal_lines jl
                   JOIN journal_entries je ON je.id=jl.entry_id WHERE jl.account_id=?
                   ORDER BY je.id""", (aid,)):
            bal += (r[2] - r[3]) if acc["type"] in DEBIT_NORMAL else (r[3] - r[2])
            rows.append({"date": r[0], "memo": r[1], "debit": r[2], "credit": r[3],
                         "balance": round(bal, 2)})
        return {"account": acc, "entries": rows, "balance": round(bal, 2)}

    def trial_balance(self):
        rows, td, tc = [], 0.0, 0.0
        for a in self.db.conn.execute("SELECT * FROM accounts ORDER BY code"):
            s = self.db.conn.execute(
                "SELECT COALESCE(SUM(debit),0),COALESCE(SUM(credit),0) FROM journal_lines WHERE account_id=?",
                (a["id"],)).fetchone()
            net = round(s[0] - s[1], 2)
            debit_bal = net if net > 0 else 0.0
            credit_bal = -net if net < 0 else 0.0
            td += debit_bal; tc += credit_bal
            rows.append({"code": a["code"], "name": a["name"], "type": a["type"],
                         "debit": debit_bal, "credit": credit_bal})
        return {"rows": rows, "total_debit": round(td, 2), "total_credit": round(tc, 2),
                "balanced": round(td, 2) == round(tc, 2)}

    def journal(self, limit=100):
        out = []
        for e in self.db.conn.execute("SELECT * FROM journal_entries ORDER BY id DESC LIMIT ?", (limit,)):
            lines = [dict(r) for r in self.db.conn.execute(
                """SELECT a.code,a.name,jl.debit,jl.credit FROM journal_lines jl
                   JOIN accounts a ON a.id=jl.account_id WHERE jl.entry_id=?""", (e["id"],))]
            out.append({**dict(e), "lines": lines})
        return out

    def trial_balance_text(self):
        tb = self.trial_balance()
        lines = ["Trial Balance", "-" * 64, f"{'Code':<6}{'Account':<28}{'Debit':>14}{'Credit':>14}"]
        for r in tb["rows"]:
            if r["debit"] or r["credit"]:
                lines.append(f"{r['code']:<6}{r['name']:<28}{r['debit']:>14.2f}{r['credit']:>14.2f}")
        lines += ["-" * 64, f"{'TOTAL':<34}{tb['total_debit']:>14.2f}{tb['total_credit']:>14.2f}",
                  f"Balanced: {tb['balanced']}"]
        return "\n".join(lines)
