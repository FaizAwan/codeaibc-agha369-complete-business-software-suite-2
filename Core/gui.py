"""Per-app offline desktop GUI (tkinter, stdlib) - RICH PROFESSIONAL EDITION.

Every one of the 78 apps shares this single GUI, so upgrading it here upgrades
all apps at once: gradient-style header with logo badge, KPI dashboard cards,
icon tabs, modern rounded-look buttons with hover states, styled entries,
scrollable report panels, status footer, per-category accent colours and
persisted dark/light + English / Roman Urdu / Urdu-script language toggle.

Each app gets: Dashboard, Customers, Inventory (+barcode labels), POS,
ONE TAB PER SPECIALIZED MODULE (own form, records list, status-change
actions using that module's workflow), Accounting (journal + trial
balance), Employees & Attendance, Reports (PDF/Excel/CSV/backup).
Import-safe headless: tkinter only touched inside run_gui().
"""
import datetime, os

# Rich professional palette (original keys kept for compatibility)
THEMES = {
    "light": {"bg": "#eef2fb", "fg": "#13203c", "entry_bg": "#ffffff", "accent": "#2563eb",
              "accent2": "#7c3aed", "card": "#ffffff", "muted": "#5b6b8c", "header": "#0b1e4b",
              "header_fg": "#ffffff", "border": "#c9d6f2", "good": "#059669", "warn": "#d97706"},
    "dark": {"bg": "#0a1122", "fg": "#eef4ff", "entry_bg": "#16213d", "accent": "#38bdf8",
             "accent2": "#a78bfa", "card": "#121e3a", "muted": "#9db1d6", "header": "#070f28",
             "header_fg": "#ffffff", "border": "#2a3d6b", "good": "#34d399", "warn": "#fbbf24"},
}
# A distinct, attractive accent for every business category
CATEGORY_ACCENTS = {
    "Education": "#2563eb", "FashionAndLifestyle": "#db2777", "FoodAndHospitality": "#ea580c",
    "HealthAndMedical": "#059669", "OtherBusinesses": "#7c3aed", "PropertyAndConstruction": "#b45309",
    "RepairAndServices": "#0891b2", "RetailAndTrade": "#4f46e5", "TravelAndEvents": "#0d9488",
}
TAB_ICONS = {"dashboard": "🏠", "customers": "👥", "inventory": "📦", "pos": "🧾",
             "accounting": "📒", "employees": "🧑‍💼", "reports": "📊"}
FONTS = {"title": ("Segoe UI", 17, "bold"), "subtitle": ("Segoe UI", 10),
         "body": ("Segoe UI", 10), "bold": ("Segoe UI", 10, "bold"),
         "kpi_value": ("Segoe UI", 19, "bold"), "kpi_label": ("Segoe UI", 9, "bold"),
         "mono": ("Consolas", 11), "tab": ("Segoe UI", 10, "bold")}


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
             "theme": engine.db.get_setting("ui_theme", "dark")}
    if state["lang"] not in LANGUAGES: state["lang"] = "en"
    if state["theme"] not in THEMES: state["theme"] = "dark"
    accent = CATEGORY_ACCENTS.get(config.get("category", ""), "#2563eb")
    root = tk.Tk()
    root.title(f"{config['name']} — TechAgha Business Software (Offline)")
    root.geometry("1220x780"); root.minsize(980, 620)
    try: root.state("zoomed")
    except Exception: pass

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
        style.configure(".", background=theme["bg"], foreground=theme["fg"], font=FONTS["body"])
        style.configure("TFrame", background=theme["bg"])
        style.configure("Card.TFrame", background=theme["card"], relief="solid", borderwidth=1)
        style.configure("TLabel", background=theme["bg"], foreground=theme["fg"], font=FONTS["body"])
        style.configure("Card.TLabel", background=theme["card"], foreground=theme["fg"])
        style.configure("Muted.TLabel", background=theme["bg"], foreground=theme["muted"], font=FONTS["subtitle"])
        style.configure("Header.TLabel", background=theme["header"], foreground=theme["header_fg"])
        style.configure("TButton", background=accent, foreground="#ffffff", font=FONTS["bold"],
                        padding=(16, 9), borderwidth=0, focusthickness=2, focuscolor=theme["accent"])
        style.map("TButton", background=[("active", theme["accent2"]), ("pressed", theme["accent"])],
                  foreground=[("active", "#ffffff")])
        style.configure("Ghost.TButton", background=theme["card"], foreground=theme["fg"],
                        font=FONTS["bold"], padding=(14, 8), borderwidth=1)
        style.map("Ghost.TButton", background=[("active", accent)], foreground=[("active", "#ffffff")])
        style.configure("TEntry", fieldbackground=theme["entry_bg"], foreground=theme["fg"],
                        padding=(9, 7), bordercolor=theme["border"], lightcolor=theme["border"],
                        darkcolor=theme["border"], insertcolor=theme["fg"])
        style.map("TEntry", bordercolor=[("focus", accent)], lightcolor=[("focus", accent)])
        style.configure("TCombobox", fieldbackground=theme["entry_bg"], foreground=theme["fg"],
                        padding=(9, 7), arrowcolor=accent)
        style.configure("TNotebook", background=theme["bg"], borderwidth=0, tabmargins=(10, 8, 10, 0))
        style.configure("TNotebook.Tab", background=theme["card"], foreground=theme["muted"],
                        font=FONTS["tab"], padding=(18, 11), borderwidth=0)
        style.map("TNotebook.Tab", background=[("selected", accent)], foreground=[("selected", "#ffffff")],
                  expand=[("selected", (1, 2, 1, 0))])
        style.configure("Treeview", background=theme["entry_bg"], foreground=theme["fg"],
                        fieldbackground=theme["entry_bg"], rowheight=30, font=FONTS["body"])
        style.configure("Treeview.Heading", background=accent, foreground="#ffffff", font=FONTS["bold"], padding=(8, 7))
        style.configure("Vertical.TScrollbar", background=accent, troughcolor=theme["bg"], borderwidth=0, arrowcolor="#ffffff")
        style.configure("TLabelframe", background=theme["card"], foreground=theme["fg"], bordercolor=theme["border"], relief="solid")
        style.configure("TLabelframe.Label", background=theme["card"], foreground=accent, font=FONTS["bold"])

        # ---------- Rich header: logo badge, title, category, date, controls ----------
        header = tk.Frame(root, bg=theme["header"]); header.pack(fill="x")
        tk.Frame(header, bg=accent, height=5).pack(fill="x", side="top")
        inner = tk.Frame(header, bg=theme["header"]); inner.pack(fill="x", padx=20, pady=14)
        badge = tk.Label(inner, text="⬢", bg=accent, fg="#ffffff", font=("Segoe UI", 24, "bold"),
                         width=3, pady=6); badge.pack(side="left", padx=(0, 14))
        titles = tk.Frame(inner, bg=theme["header"]); titles.pack(side="left")
        tk.Label(titles, text=config["name"], bg=theme["header"], fg="#ffffff",
                 font=FONTS["title"]).pack(anchor="w")
        tk.Label(titles, text=f"{config['category']}  •  TechAgha Business Software  •  "
                              f"{datetime.date.today().strftime('%A, %d %B %Y')}",
                 bg=theme["header"], fg="#bcd2ff", font=FONTS["subtitle"]).pack(anchor="w")
        lang_v = tk.StringVar(value=LANG_NAMES[lang])
        def set_lang(_e=None):
            for code, name in LANG_NAMES.items():
                if name == lang_v.get(): state["lang"] = code
            engine.db.set_setting("ui_language", state["lang"]); build()
        def toggle_theme():
            state["theme"] = "dark" if state["theme"] == "light" else "light"
            engine.db.set_setting("ui_theme", state["theme"]); build()
        ttk.Button(inner, text=("🌙 " + L("dark_mode")) if state["theme"] == "light"
                   else ("☀️ " + L("light_mode")), command=toggle_theme).pack(side="right", padx=(10, 0))
        cb = ttk.Combobox(inner, textvariable=lang_v, values=list(LANG_NAMES.values()),
                          state="readonly", width=16)
        cb.pack(side="right", padx=6); cb.bind("<<ComboboxSelected>>", set_lang)
        tk.Label(inner, text="🌐 " + L("language"), bg=theme["header"], fg="#bcd2ff",
                 font=FONTS["bold"]).pack(side="right")

        nb = ttk.Notebook(root); nb.pack(fill="both", expand=True, padx=14, pady=(4, 10))
        status = tk.Label(root, text=f"●  {config['name']} ready  •  Offline  •  Data saved locally",
                          bg=theme["header"], fg="#bcd2ff", font=FONTS["subtitle"], anchor="w", padx=16, pady=6)
        status.pack(fill="x", side="bottom")

        def tab(key, title=None):
            f = ttk.Frame(nb, padding=14)
            icon = TAB_ICONS.get(key, "✦")
            nb.add(f, text=f" {icon}  {title if title is not None else L(key)} ")
            return f
        def text_box(parent):
            wrap = tk.Frame(parent, bg=theme["border"], padx=1, pady=1)
            wrap.pack(fill="both", expand=True, pady=(10, 0))
            tx = tk.Text(wrap, wrap="word", bg=theme["entry_bg"], fg=theme["fg"],
                         font=FONTS["mono"], padx=16, pady=14, relief="flat", borderwidth=0,
                         insertbackground=accent, selectbackground=accent, selectforeground="#ffffff",
                         spacing1=3, spacing3=3)
            sb = ttk.Scrollbar(wrap, orient="vertical", command=tx.yview)
            tx.configure(yscrollcommand=sb.set)
            sb.pack(side="right", fill="y"); tx.pack(fill="both", expand=True, side="left")
            return tx
        def show(box, content):
            box.delete("1.0", "end"); box.insert("end", content)
            status.configure(text=f"●  Updated {datetime.datetime.now().strftime('%I:%M %p')}  •  {config['name']}")
        def field(parent, label, var, width=18):
            ttk.Label(parent, text=label, font=FONTS["bold"]).pack(side="left", padx=(10, 3), pady=6)
            ttk.Entry(parent, textvariable=var, width=width).pack(side="left", padx=2, pady=6)
        def action_bar(parent):
            bar = ttk.Frame(parent); bar.pack(fill="x", pady=(0, 4)); return bar
        def btn(parent, text, command, ghost=False):
            b = ttk.Button(parent, text=text, command=command,
                           style="Ghost.TButton" if ghost else "TButton")
            b.pack(side="left", padx=(8, 0), pady=6); return b

        # ---------- Dashboard with KPI cards ----------
        f = tab("dashboard"); bar = action_bar(f)
        cards = ttk.Frame(f); cards.pack(fill="x", pady=(4, 2))
        kpi_vars = {}
        kpi_defs = [("💰", "Sales / Records", accent), ("👥", "Customers", "#db2777"),
                    ("📦", "Products", "#059669"), ("⚠️", "Alerts", theme["warn"])]
        for i, (icon, label, colour) in enumerate(kpi_defs):
            card = tk.Frame(cards, bg=theme["card"], highlightbackground=theme["border"], highlightthickness=1)
            card.grid(row=0, column=i, sticky="nsew", padx=6, pady=6); cards.columnconfigure(i, weight=1)
            tk.Frame(card, bg=colour, height=5).pack(fill="x")
            tk.Label(card, text=f"{icon}  {label.upper()}", bg=theme["card"], fg=theme["muted"],
                     font=FONTS["kpi_label"]).pack(anchor="w", padx=16, pady=(12, 2))
            var = tk.StringVar(value="—"); kpi_vars[label] = var
            tk.Label(card, textvariable=var, bg=theme["card"], fg=theme["fg"],
                     font=FONTS["kpi_value"]).pack(anchor="w", padx=16, pady=(0, 14))
        dash = text_box(f)
        def refresh_dash():
            d, s, a = engine.dashboard(), specialized.summary(), specialized.alerts()
            alert_count = len(a["overdue"]) + len(a["due_soon"]) + len(a["expired_products"]) + len(a["low_stock"])
            kpi_vars["Sales / Records"].set(str(s["total_records"]))
            kpi_vars["Customers"].set(str(d.get("customers", d.get("total_customers", "—"))))
            kpi_vars["Products"].set(str(d.get("products", d.get("total_products", "—"))))
            kpi_vars["Alerts"].set(str(alert_count))
            lines = [f"✦ {config['name']} ({config['category']})", "═" * 52]
            lines += [f"  ▸ {k}: {v}" for k, v in d.items()]
            lines += ["", f"  ▸ Specialized records: {s['total_records']}   {L('balance')}: {s['balance_total']}",
                      f"  ▸ {L('alerts')}: overdue={len(a['overdue'])} due_soon={len(a['due_soon'])} "
                      f"expired={len(a['expired_products'])} low_stock={len(a['low_stock'])}",
                      f"  ▸ {L('calculators')}: {', '.join(specialized.calculators())}"]
            show(dash, "\n".join(lines))
        btn(bar, "↻  " + L("refresh"), guard(refresh_dash))
        ttk.Label(bar, text="  Live overview of your business", style="Muted.TLabel").pack(side="left", padx=8)

        # ---------- Customers ----------
        f = tab("customers"); bar = action_bar(f); cust = text_box(f)
        name_v, phone_v = tk.StringVar(), tk.StringVar()
        field(bar, L("name"), name_v); field(bar, L("phone"), phone_v)
        def list_cust():
            rows = engine.db.conn.execute("SELECT id,name,phone,balance FROM customers ORDER BY id")
            show(cust, "\n".join(f"  👤 #{r[0]}  {r[1]}   {r[2] or ''}   {L('balance')} = {r[3]}" for r in rows)
                 or L("no_records"))
        btn(bar, "＋  " + L("add"), guard(
            lambda: (engine.add_customer(name_v.get().strip() or "Customer", phone_v.get()), list_cust())))
        btn(bar, L("list"), guard(list_cust), ghost=True)

        # ---------- Inventory ----------
        f = tab("inventory"); bar = action_bar(f); inv = text_box(f)
        pname, pprice, pstock, psku = (tk.StringVar() for _ in range(4))
        field(bar, L("name"), pname); field(bar, L("price"), pprice, 10)
        field(bar, L("stock"), pstock, 10); field(bar, "SKU/Barcode", psku, 14)
        def list_inv():
            rows = engine.db.conn.execute("SELECT id,name,sku,sale_price,stock FROM products ORDER BY id")
            show(inv, "\n".join(f"  📦 #{r[0]}  {r[1]}   sku={r[2] or '-'}   {L('price')}={r[3]}   {L('stock')}={r[4]}"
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
        btn(bar, "＋  " + L("add"), guard(add_prod))
        btn(bar, L("list"), guard(list_inv), ghost=True)
        btn(bar, "🏷️  " + L("barcode"), guard(barcode_label), ghost=True)

        # ---------- POS ----------
        f = tab("pos"); bar = action_bar(f); pos = text_box(f)
        pid_v, qty_v, paid_v = tk.StringVar(), tk.StringVar(value="1"), tk.StringVar(value="0")
        field(bar, "Product ID", pid_v, 10); field(bar, L("qty"), qty_v, 8); field(bar, L("paid"), paid_v, 10)
        def do_sale():
            s = engine.create_sale([(int(pid_v.get()), float(qty_v.get()))], paid=float(paid_v.get() or 0))
            show(pos, engine.invoice_text(s["sale_id"])); refresh_dash()
        btn(bar, "🧾  " + L("create_sale"), guard(do_sale))

        # ---------- One specialized screen (tab) per module of THIS app ----------
        for module in config["specialized_modules"]:
            f = tab(module, module); bar = action_bar(f)
            bar2 = action_bar(f); box = text_box(f)
            flow = flow_for(module)
            title_v, amt_v, paid2_v, due_v = (tk.StringVar() for _ in range(4))
            amt_v.set("0"); paid2_v.set("0")
            field(bar, L("title"), title_v, 24); field(bar, L("amount"), amt_v, 10)
            field(bar, L("paid"), paid2_v, 10); field(bar, L("due_date"), due_v, 13)
            rid_v, status_v = tk.StringVar(), tk.StringVar(value=flow[0])
            field(bar2, L("record_id"), rid_v, 8)
            ttk.Label(bar2, text=L("status"), font=FONTS["bold"]).pack(side="left", padx=(10, 3))
            ttk.Combobox(bar2, textvariable=status_v, values=flow, state="readonly",
                         width=16).pack(side="left", padx=2)
            def make_list(module=module, box=box):
                def list_mod():
                    rows = specialized.list(module=module)
                    show(box, "\n".join(
                        f"  ✦ #{r['id']}  {r['title']} — {r['status']}   {L('amount')}={r['amount']} "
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
            btn(bar, "＋  " + L("add_record"), guard(make_add()))
            btn(bar, L("list"), guard(list_mod), ghost=True)
            btn(bar2, L("change_status"), guard(make_trans()))
            ttk.Label(bar2, text="  " + "  →  ".join(flow), style="Muted.TLabel").pack(side="left", padx=8)
            list_mod()

        # ---------- Accounting ----------
        f = tab("accounting"); bar = action_bar(f); acc_box = text_box(f)
        acc_v, debit_v, credit_v, memo_v = (tk.StringVar() for _ in range(4))
        field(bar, L("account") + " (code)", acc_v, 10); field(bar, L("debit"), debit_v, 10)
        field(bar, L("credit"), credit_v, 10); field(bar, L("title"), memo_v, 18)
        pending = []
        def add_line():
            pending.append((acc_v.get().strip(), float(debit_v.get() or 0), float(credit_v.get() or 0)))
            show(acc_box, "\n".join(f"  {a}   {L('debit')}={d}   {L('credit')}={c}" for a, d, c in pending))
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
                lines += [f"     {l['code']} {l['name']}: {L('debit')}={l['debit']} {L('credit')}={l['credit']}"
                          for l in e["lines"]]
            show(acc_box, "\n".join(lines) or L("no_records"))
        btn(bar, "＋ Line", guard(add_line), ghost=True)
        btn(bar, L("post_entry"), guard(post_entry))
        btn(bar, L("trial_balance"), guard(show_tb), ghost=True)
        btn(bar, L("journal"), guard(show_journal), ghost=True)

        # ---------- Employees & Attendance ----------
        f = tab("employees"); bar = action_bar(f)
        bar2 = action_bar(f); emp_box = text_box(f)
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
                f"  🧑 #{r[0]}  {r[1]} ({r[2] or ''})  {L('salary')}={r[3]}   "
                f"{L('attendance')}: {att.get(r[0], {}).get('present_percent', 0)}%"
                for r in rows) or L("no_records"))
        btn(bar, "＋  " + L("add"), guard(
            lambda: (engine.add_employee(ename.get().strip() or "Employee", erole.get(),
                                         float(esalary.get() or 0)), list_emp())))
        btn(bar2, "✔  " + L("mark_attendance"), guard(
            lambda: (engine.mark_attendance(int(eid_v.get()), edate_v.get().strip(), estatus_v.get()),
                     list_emp())))
        btn(bar2, L("list"), guard(list_emp), ghost=True)

        # ---------- Reports ----------
        f = tab("reports"); bar = action_bar(f); rep = text_box(f)
        def save_as(ext, fn):
            p = filedialog.asksaveasfilename(defaultextension=ext)
            if p: fn(p); messagebox.showinfo(L("saved"), p)
        btn(bar, "📊  " + L("summary"), guard(
            lambda: show(rep, reports.summary_text() + "\n\n" + engine.accounting.trial_balance_text())))
        btn(bar, L("export_pdf"), guard(lambda: save_as(".pdf", reports.export_pdf)), ghost=True)
        btn(bar, L("export_xlsx"), guard(lambda: save_as(".xlsx", reports.export_xlsx)), ghost=True)
        btn(bar, L("export_csv"), guard(
            lambda: save_as(".csv", lambda p: reports.export_csv("sales", p))), ghost=True)
        btn(bar, "💾  " + L("backup"), guard(lambda: save_as(".db", engine.db.backup)), ghost=True)

        refresh_dash(); list_cust(); list_inv(); list_emp(); show_tb()
    build()
    root.mainloop()


# --- Customer entry gate (security) ---------------------------------------
# Before entering any of the 78 apps, the customer must enter name, email,
# WhatsApp number and address. Saved in the app database and prefilled next
# time, but confirmation is required on every entry. Rich GUI unchanged.
_run_gui_rich = run_gui

def _customer_entry_gate(engine, config):
    import json as _json, re as _re
    import tkinter as tk
    from tkinter import ttk, messagebox
    accent = CATEGORY_ACCENTS.get(config.get("category", ""), "#2563eb")
    try:
        saved = _json.loads(engine.db.get_setting("customer_entry", "{}") or "{}")
    except Exception:
        saved = {}
    result = {"ok": False}
    win = tk.Tk()
    win.title(f"Customer Entry — {config['name']}")
    win.geometry("500x600"); win.minsize(440, 540); win.configure(bg="#0a1122")
    win.resizable(False, False)
    style = ttk.Style(win)
    try: style.theme_use("clam")
    except Exception: pass
    style.configure(".", background="#0a1122", foreground="#eef4ff", font=FONTS["body"])
    style.configure("TLabel", background="#0a1122", foreground="#eef4ff", font=FONTS["bold"])
    style.configure("TEntry", fieldbackground="#16213d", foreground="#eef4ff",
                    padding=(10, 8), insertcolor="#eef4ff")
    style.configure("TButton", background=accent, foreground="#ffffff",
                    font=("Segoe UI", 11, "bold"), padding=(16, 11), borderwidth=0)
    style.map("TButton", background=[("active", "#7c3aed")])
    tk.Frame(win, bg=accent, height=6).pack(fill="x")
    body = tk.Frame(win, bg="#0a1122"); body.pack(fill="both", expand=True, padx=34, pady=24)
    tk.Label(body, text="🔐", bg=accent, fg="#ffffff", font=("Segoe UI", 24, "bold"),
             width=3, pady=6).pack(anchor="w")
    tk.Label(body, text=f"Customer Entry — {config['name']}", bg="#0a1122", fg="#ffffff",
             font=("Segoe UI", 16, "bold")).pack(anchor="w", pady=(14, 4))
    tk.Label(body, text="Pehle customer ki details enter karen, phir app khulega.\n"
                        "Enter customer details first, then the app will open.",
             bg="#0a1122", fg="#9db1d6", font=FONTS["subtitle"], justify="left").pack(anchor="w", pady=(0, 16))
    vars_ = {}
    for key, label, hint in (("name", "👤 Customer Name *", "e.g. Ahmed Khan"),
                             ("email", "✉️ Email *", "e.g. ahmed@example.com"),
                             ("whatsapp", "💬 WhatsApp Number *", "e.g. 0300 1234567"),
                             ("address", "📍 Address *", "Shop / street, city")):
        ttk.Label(body, text=label).pack(anchor="w", pady=(8, 3))
        var = tk.StringVar(value=saved.get(key, "")); vars_[key] = var
        entry = ttk.Entry(body, textvariable=var, font=("Segoe UI", 11))
        entry.pack(fill="x")
        if key == "name": first = entry
    error = tk.Label(body, text="", bg="#0a1122", fg="#fca5a5", font=FONTS["bold"], wraplength=420)
    error.pack(anchor="w", pady=(12, 2))
    def submit():
        data = {k: v.get().strip() for k, v in vars_.items()}
        msg = ""
        if len(data["name"]) < 2: msg = "Please enter the customer name."
        elif not _re.match(r"^[^\s@]+@[^\s@]+\.[^\s@]+$", data["email"]):
            msg = "Please enter a valid email address."
        elif len(_re.sub(r"[^0-9]", "", data["whatsapp"])) < 10:
            msg = "Please enter a valid WhatsApp number (at least 10 digits)."
        elif len(data["address"]) < 8: msg = "Please enter the full address."
        if msg:
            error.configure(text="⚠️ " + msg); return
        try:
            engine.db.set_setting("customer_entry", _json.dumps(data))
            entries = _json.loads(engine.db.get_setting("customer_entries", "[]") or "[]")
            entries.append({**data, "app": config["name"],
                            "at": datetime.datetime.now().isoformat(timespec="seconds")})
            engine.db.set_setting("customer_entries", _json.dumps(entries[-200:]))
        except Exception:
            pass
        result["ok"] = True; win.destroy()
    ttk.Button(body, text="✔  Save & Enter App", command=submit).pack(fill="x", pady=(10, 8))
    ttk.Button(body, text="Cancel", command=win.destroy).pack(fill="x")
    tk.Label(body, text="🔒 Security entry — details stay saved on this computer only.",
             bg="#0a1122", fg="#7c8db0", font=FONTS["subtitle"]).pack(pady=(14, 0))
    win.bind("<Return>", lambda _e: submit())
    win.bind("<Escape>", lambda _e: win.destroy())
    first.focus_set()
    win.mainloop()
    return result["ok"]

def run_gui(engine, config, specialized=None):
    if _customer_entry_gate(engine, config):
        _run_gui_rich(engine, config, specialized)
