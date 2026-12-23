"""Per-app offline desktop GUI (tkinter, stdlib).

Each app gets: Dashboard, Customers, Inventory (+barcode labels), POS,
ONE TAB PER SPECIALIZED MODULE (own form, records list, status-change
actions using that module's workflow), Accounting (journal + trial
balance), Employees & Attendance, Reports (PDF/Excel/CSV/backup).
Top bar: English / Roman Urdu / Urdu-script language toggle and
dark/light mode toggle; both persist in the app database settings.
Import-safe headless: tkinter only touched inside run_gui().
"""
import datetime, os

THEMES = {
    "light": {"bg": "#f4f4f5", "fg": "#111111", "entry_bg": "#ffffff", "accent": "#6d28d9"},
    "dark": {"bg": "#17141f", "fg": "#f3f0ff", "entry_bg": "#241f33", "accent": "#a855f7"},
}

def run_gui(engine, config, specialized=None):
    import tkinter as tk
    from tkinter import ttk, messagebox, filedialog
    from .reports import Reports
    from .specialized import SpecializedService, flow_for
    from .i18n import t, LANG_NAMES, LANGUAGES
    from . import barcode as barcode_mod
    if specialized is None:
        specialized = SpecializedService(engine, config["name"], config["category"],
                                         config["specialized_modules"])
    reports = Reports(engine)
    state = {"lang": engine.db.get_setting("ui_language", "en"),
             "theme": engine.db.get_setting("ui_theme", "light")}
    if state["lang"] not in LANGUAGES: state["lang"] = "en"
    if state["theme"] not in THEMES: state["theme"] = "light"
    root = tk.Tk()
    root.title(f"{config['name']} - TechAgha Business Software (Offline)")
    root.geometry("1080x680")

    def guard(fn):
        def wrapped():
            try: fn()
            except Exception as e: messagebox.showerror("Error", str(e))
        return wrapped

    def build():
        for w in root.winfo_children(): w.destroy()
        lang, theme = state["lang"], THEMES[state["theme"]]
        L = lambda k: t(k, lang)
        root.configure(bg=theme["bg"])
        style = ttk.Style(root)
        try: style.theme_use("clam")
        except Exception: pass
        style.configure(".", background=theme["bg"], foreground=theme["fg"])
        style.configure("TFrame", background=theme["bg"])
        style.configure("TLabel", background=theme["bg"], foreground=theme["fg"])
        style.configure("TButton", background=theme["accent"], foreground="#ffffff")
        style.configure("TNotebook", background=theme["bg"])
        style.configure("TNotebook.Tab", background=theme["bg"], foreground=theme["fg"])
        top = ttk.Frame(root); top.pack(fill="x", padx=8, pady=6)
        ttk.Label(top, text=f"{config['name']}  ({config['category']})").pack(side="left")
        ttk.Label(top, text=L("language")).pack(side="right")
        lang_v = tk.StringVar(value=LANG_NAMES[lang])
        def set_lang(_e=None):
            for code, name in LANG_NAMES.items():
                if name == lang_v.get(): state["lang"] = code
            engine.db.set_setting("ui_language", state["lang"]); build()
        cb = ttk.Combobox(top, textvariable=lang_v, values=list(LANG_NAMES.values()),
                          state="readonly", width=16)
        cb.pack(side="right", padx=6); cb.bind("<<ComboboxSelected>>", set_lang)
        def toggle_theme():
            state["theme"] = "dark" if state["theme"] == "light" else "light"
            engine.db.set_setting("ui_theme", state["theme"]); build()
        ttk.Button(top, text=L("dark_mode") if state["theme"] == "light" else L("light_mode"),
                   command=toggle_theme).pack(side="right", padx=6)
        nb = ttk.Notebook(root); nb.pack(fill="both", expand=True)
        def tab(title):
            f = ttk.Frame(nb); nb.add(f, text=title); return f
        def text_box(parent):
            tx = tk.Text(parent, wrap="word", bg=theme["entry_bg"], fg=theme["fg"])
            tx.pack(fill="both", expand=True, side="bottom"); return tx
        def show(box, content):
            box.delete("1.0", "end"); box.insert("end", content)
        def field(parent, label, var, width=18):
            ttk.Label(parent, text=label).pack(side="left", padx=2)
            ttk.Entry(parent, textvariable=var, width=width).pack(side="left", padx=2)

        f = tab(L("dashboard")); bar = ttk.Frame(f); bar.pack(fill="x"); dash = text_box(f)
        def refresh_dash():
            d, s, a = engine.dashboard(), specialized.summary(), specialized.alerts()
            lines = [f"{config['name']} ({config['category']})", "=" * 50]
            lines += [f"{k}: {v}" for k, v in d.items()]
            lines += ["", f"Specialized records: {s['total_records']}  {L('balance')}: {s['balance_total']}",
                      f"{L('alerts')}: overdue={len(a['overdue'])} due_soon={len(a['due_soon'])} "
                      f"expired={len(a['expired_products'])} low_stock={len(a['low_stock'])}",
                      f"{L('calculators')}: {', '.join(specialized.calculators())}"]
            show(dash, "\n".join(lines))
        ttk.Button(bar, text=L("refresh"), command=guard(refresh_dash)).pack(side="left")

        f = tab(L("customers")); bar = ttk.Frame(f); bar.pack(fill="x"); cust = text_box(f)
        name_v, phone_v = tk.StringVar(), tk.StringVar()
        field(bar, L("name"), name_v); field(bar, L("phone"), phone_v)
        def list_cust():
            rows = engine.db.conn.execute("SELECT id,name,phone,balance FROM customers ORDER BY id")
            show(cust, "\n".join(f"#{r[0]} {r[1]}  {r[2] or ''}  {L('balance')}={r[3]}" for r in rows)
                 or L("no_records"))
        ttk.Button(bar, text=L("add"), command=guard(
            lambda: (engine.add_customer(name_v.get().strip() or "Customer", phone_v.get()), list_cust()))).pack(side="left")
        ttk.Button(bar, text=L("list"), command=guard(list_cust)).pack(side="left")

        f = tab(L("inventory")); bar = ttk.Frame(f); bar.pack(fill="x"); inv = text_box(f)
        pname, pprice, pstock, psku = (tk.StringVar() for _ in range(4))
        field(bar, L("name"), pname); field(bar, L("price"), pprice, 10)
        field(bar, L("stock"), pstock, 10); field(bar, "SKU/Barcode", psku, 14)
        def list_inv():
            rows = engine.db.conn.execute("SELECT id,name,sku,sale_price,stock FROM products ORDER BY id")
            show(inv, "\n".join(f"#{r[0]} {r[1]}  sku={r[2] or '-'}  {L('price')}={r[3]}  {L('stock')}={r[4]}"
                                for r in rows) or L("no_records"))
        def add_prod():
            engine.add_product(pname.get().strip() or "Product", sku=psku.get().strip() or None,
                               sale_price=float(pprice.get() or 0), stock=float(pstock.get() or 0))
            list_inv()
        def barcode_label():
            code = psku.get().strip() or pname.get().strip()
            if not code: raise ValueError("SKU/Barcode likhen pehle")
            path = filedialog.asksaveasfilename(defaultextension=".pdf",
                                                initialfile=f"barcode-{code}.pdf")
            if path:
                barcode_mod.pdf_label(code, path, name=pname.get().strip(),
                                      price=float(pprice.get() or 0) or None, copies=12)
                messagebox.showinfo(L("saved"), path)
        ttk.Button(bar, text=L("add"), command=guard(add_prod)).pack(side="left")
        ttk.Button(bar, text=L("list"), command=guard(list_inv)).pack(side="left")
        ttk.Button(bar, text=L("barcode"), command=guard(barcode_label)).pack(side="left")

        f = tab(L("pos")); bar = ttk.Frame(f); bar.pack(fill="x"); pos = text_box(f)
        pid_v, qty_v, paid_v = tk.StringVar(), tk.StringVar(value="1"), tk.StringVar(value="0")
        field(bar, "Product ID", pid_v, 10); field(bar, L("qty"), qty_v, 8); field(bar, L("paid"), paid_v, 10)
        def do_sale():
            s = engine.create_sale([(int(pid_v.get()), float(qty_v.get()))], paid=float(paid_v.get() or 0))
            show(pos, engine.invoice_text(s["sale_id"])); refresh_dash()
        ttk.Button(bar, text=L("create_sale"), command=guard(do_sale)).pack(side="left")

        # One specialized screen (tab) per module of THIS app
        for module in config["specialized_modules"]:
            f = tab(module); bar = ttk.Frame(f); bar.pack(fill="x")
            bar2 = ttk.Frame(f); bar2.pack(fill="x"); box = text_box(f)
            flow = flow_for(module)
            title_v, amt_v, paid2_v, due_v = (tk.StringVar() for _ in range(4))
            amt_v.set("0"); paid2_v.set("0")
            field(bar, L("title"), title_v, 24); field(bar, L("amount"), amt_v, 10)
            field(bar, L("paid"), paid2_v, 10); field(bar, L("due_date"), due_v, 13)
            rid_v, status_v = tk.StringVar(), tk.StringVar(value=flow[0])
            field(bar2, L("record_id"), rid_v, 8)
            ttk.Label(bar2, text=L("status")).pack(side="left", padx=2)
            ttk.Combobox(bar2, textvariable=status_v, values=flow, state="readonly",
                         width=16).pack(side="left", padx=2)
            def make_list(module=module, box=box):
                def list_mod():
                    rows = specialized.list(module=module)
                    show(box, "\n".join(
                        f"#{r['id']} {r['title']} - {r['status']} {L('amount')}={r['amount']} "
                        f"{L('paid')}={r['paid']} {L('balance')}={r['balance']}"
                        + (f" due={r['due_date']}" if r["due_date"] else "")
                        for r in rows) or L("no_records"))
                return list_mod
            list_mod = make_list()
            def make_add(module=module, title_v=title_v, amt_v=amt_v, paid2_v=paid2_v,
                         due_v=due_v, list_mod=list_mod):
                def add_mod():
                    rid = specialized.create(module, title_v.get().strip() or "Record",
                                             amount=float(amt_v.get() or 0),
                                             paid=float(paid2_v.get() or 0),
                                             due_date=due_v.get().strip() or None)
                    list_mod(); messagebox.showinfo(L("saved"), f"#{rid} {module}")
                return add_mod
            def make_trans(rid_v=rid_v, status_v=status_v, list_mod=list_mod):
                def trans():
                    specialized.transition(int(rid_v.get()), status_v.get()); list_mod()
                return trans
            ttk.Button(bar, text=L("add_record"), command=guard(make_add())).pack(side="left")
            ttk.Button(bar, text=L("list"), command=guard(list_mod)).pack(side="left")
            ttk.Button(bar2, text=L("change_status"), command=guard(make_trans())).pack(side="left")
            ttk.Label(bar2, text=" -> ".join(flow)).pack(side="left", padx=8)
            list_mod()

        f = tab(L("accounting")); bar = ttk.Frame(f); bar.pack(fill="x"); acc_box = text_box(f)
        acc_v, debit_v, credit_v, memo_v = (tk.StringVar() for _ in range(4))
        field(bar, L("account") + " (code)", acc_v, 10); field(bar, L("debit"), debit_v, 10)
        field(bar, L("credit"), credit_v, 10); field(bar, L("title"), memo_v, 18)
        pending = []
        def add_line():
            pending.append((acc_v.get().strip(), float(debit_v.get() or 0), float(credit_v.get() or 0)))
            show(acc_box, "\n".join(f"{a}  {L('debit')}={d}  {L('credit')}={c}" for a, d, c in pending))
        def post_entry():
            eid = engine.accounting.post(list(pending), memo=memo_v.get().strip() or "Manual entry")
            pending.clear()
            show(acc_box, f"{L('saved')} #{eid}\n\n" + engine.accounting.trial_balance_text())
        def show_tb():
            show(acc_box, engine.accounting.trial_balance_text())
        def show_journal():
            lines = []
            for e in engine.accounting.journal(30):
                lines.append(f"#{e['id']} {e['entry_date']} {e['memo']}")
                lines += [f"   {l['code']} {l['name']}: {L('debit')}={l['debit']} {L('credit')}={l['credit']}"
                          for l in e["lines"]]
            show(acc_box, "\n".join(lines) or L("no_records"))
        ttk.Button(bar, text="+ Line", command=guard(add_line)).pack(side="left")
        ttk.Button(bar, text=L("post_entry"), command=guard(post_entry)).pack(side="left")
        ttk.Button(bar, text=L("trial_balance"), command=guard(show_tb)).pack(side="left")
        ttk.Button(bar, text=L("journal"), command=guard(show_journal)).pack(side="left")

        f = tab(L("employees")); bar = ttk.Frame(f); bar.pack(fill="x")
        bar2 = ttk.Frame(f); bar2.pack(fill="x"); emp_box = text_box(f)
        ename, erole, esalary = tk.StringVar(), tk.StringVar(), tk.StringVar(value="0")
        field(bar, L("name"), ename); field(bar, L("role"), erole, 12); field(bar, L("salary"), esalary, 10)
        eid_v = tk.StringVar(); edate_v = tk.StringVar(value=datetime.date.today().isoformat())
        estatus_v = tk.StringVar(value="present")
        field(bar2, L("employee_id"), eid_v, 8); field(bar2, L("date"), edate_v, 13)
        ttk.Combobox(bar2, textvariable=estatus_v,
                     values=["present", "absent", "leave", "half_day", "late"],
                     state="readonly", width=11).pack(side="left", padx=2)
        def list_emp():
            rows = engine.db.conn.execute("SELECT id,name,role,salary FROM employees ORDER BY id")
            att = {r["employee_id"]: r for r in engine.attendance_report()}
            show(emp_box, "\n".join(
                f"#{r[0]} {r[1]} ({r[2] or ''}) {L('salary')}={r[3]}  "
                f"{L('attendance')}: {att.get(r[0], {}).get('present_percent', 0)}%"
                for r in rows) or L("no_records"))
        ttk.Button(bar, text=L("add"), command=guard(
            lambda: (engine.add_employee(ename.get().strip() or "Employee", erole.get(),
                                         float(esalary.get() or 0)), list_emp()))).pack(side="left")
        ttk.Button(bar2, text=L("mark_attendance"), command=guard(
            lambda: (engine.mark_attendance(int(eid_v.get()), edate_v.get().strip(), estatus_v.get()),
                     list_emp()))).pack(side="left")
        ttk.Button(bar2, text=L("list"), command=guard(list_emp)).pack(side="left")

        f = tab(L("reports")); bar = ttk.Frame(f); bar.pack(fill="x"); rep = text_box(f)
        def save_as(ext, fn):
            p = filedialog.asksaveasfilename(defaultextension=ext)
            if p: fn(p); messagebox.showinfo(L("saved"), p)
        ttk.Button(bar, text=L("summary"), command=guard(
            lambda: show(rep, reports.summary_text() + "\n\n" + engine.accounting.trial_balance_text()))).pack(side="left")
        ttk.Button(bar, text=L("export_pdf"), command=guard(
            lambda: save_as(".pdf", reports.export_pdf))).pack(side="left")
        ttk.Button(bar, text=L("export_xlsx"), command=guard(
            lambda: save_as(".xlsx", reports.export_xlsx))).pack(side="left")
        ttk.Button(bar, text=L("export_csv"), command=guard(
            lambda: save_as(".csv", lambda p: reports.export_csv("sales", p)))).pack(side="left")
        ttk.Button(bar, text=L("backup"), command=guard(
            lambda: save_as(".db", engine.db.backup))).pack(side="left")

        refresh_dash(); list_cust(); list_inv(); list_emp(); show_tb()

    build()
    root.mainloop()
