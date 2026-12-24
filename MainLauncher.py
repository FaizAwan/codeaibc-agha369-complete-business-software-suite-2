"""Main Launcher - RICH PROFESSIONAL GUI: search, favourites, recent, open any
of the 78 apps (offline). Dark premium header, live search, category filter,
colour-coded app list with icons, keyboard friendly (Enter = open)."""
import json, os, sys, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__))
REG = json.load(open(os.path.join(ROOT, "Core", "registry.json")))
STATE = os.path.join(ROOT, "LocalDatabase", "launcher_state.json")
VERSION = "1.1.0"
CATEGORY_ICONS = {"Education": "🎓", "FashionAndLifestyle": "👗", "FoodAndHospitality": "🍽️",
                  "HealthAndMedical": "🏥", "OtherBusinesses": "💼",
                  "PropertyAndConstruction": "🏗️", "RepairAndServices": "🔧",
                  "RetailAndTrade": "🛍️", "TravelAndEvents": "✈️"}
CATEGORY_COLOURS = {"Education": "#2563eb", "FashionAndLifestyle": "#db2777",
                    "FoodAndHospitality": "#ea580c", "HealthAndMedical": "#059669",
                    "OtherBusinesses": "#7c3aed", "PropertyAndConstruction": "#b45309",
                    "RepairAndServices": "#0891b2", "RetailAndTrade": "#4f46e5",
                    "TravelAndEvents": "#0d9488"}
def load_state():
    try: return json.load(open(STATE))
    except Exception: return {"favorites": [], "recent": []}
def save_state(s):
    os.makedirs(os.path.dirname(STATE), exist_ok=True); json.dump(s, open(STATE, "w"), indent=2)
def app_path(name):
    return os.path.join(ROOT, "BusinessSoftware", REG[name]["category"], name, "app.py")
def open_app(name, gui=True):
    if name not in REG: raise ValueError(f"Unknown app {name}")
    s = load_state(); s["recent"] = ([name] + [r for r in s["recent"] if r != name])[:10]; save_state(s)
    return subprocess.Popen([sys.executable, app_path(name)] + (["--gui"] if gui else []))
def search(query):
    q = query.lower()
    return sorted(n for n in REG if q in n.lower() or q in REG[n]["category"].lower()
                  or any(q in m.lower() for m in REG[n]["modules"]))
def main():
    import tkinter as tk
    from tkinter import ttk
    BG, CARD, FG, MUTED, HEADER, ACCENT = "#0a1122", "#121e3a", "#eef4ff", "#9db1d6", "#070f28", "#38bdf8"
    win = tk.Tk(); win.title(f"Complete Business Software Suite v{VERSION} (Offline)")
    win.geometry("980x720"); win.minsize(760, 540); win.configure(bg=BG)
    try: win.state("zoomed")
    except Exception: pass
    style = ttk.Style(win)
    try: style.theme_use("clam")
    except Exception: pass
    style.configure(".", background=BG, foreground=FG, font=("Segoe UI", 10))
    style.configure("TFrame", background=BG)
    style.configure("TLabel", background=BG, foreground=FG)
    style.configure("TButton", background="#2563eb", foreground="#ffffff",
                    font=("Segoe UI", 10, "bold"), padding=(18, 10), borderwidth=0)
    style.map("TButton", background=[("active", "#7c3aed")])
    style.configure("Ghost.TButton", background=CARD, foreground=FG,
                    font=("Segoe UI", 10, "bold"), padding=(16, 9), borderwidth=1)
    style.map("Ghost.TButton", background=[("active", "#2563eb")], foreground=[("active", "#ffffff")])
    style.configure("TEntry", fieldbackground=CARD, foreground=FG, padding=(12, 9), insertcolor=FG)
    style.configure("TCombobox", fieldbackground=CARD, foreground=FG, padding=(10, 8), arrowcolor=ACCENT)
    style.configure("Vertical.TScrollbar", background="#2563eb", troughcolor=BG, borderwidth=0)
    # Rich header
    header = tk.Frame(win, bg=HEADER); header.pack(fill="x")
    tk.Frame(header, bg=ACCENT, height=5).pack(fill="x")
    inner = tk.Frame(header, bg=HEADER); inner.pack(fill="x", padx=24, pady=18)
    tk.Label(inner, text="⬢", bg="#2563eb", fg="#ffffff", font=("Segoe UI", 26, "bold"),
             width=3, pady=6).pack(side="left", padx=(0, 16))
    titles = tk.Frame(inner, bg=HEADER); titles.pack(side="left")
    tk.Label(titles, text="Complete Business Software Suite", bg=HEADER, fg="#ffffff",
             font=("Segoe UI", 20, "bold")).pack(anchor="w")
    tk.Label(titles, text=f"{len(REG)} professional business apps  •  Offline  •  v{VERSION}",
             bg=HEADER, fg="#bcd2ff", font=("Segoe UI", 11)).pack(anchor="w")
    # Search + category filter
    bar = ttk.Frame(win, padding=(18, 14, 18, 4)); bar.pack(fill="x")
    q = tk.StringVar(); cat = tk.StringVar(value="All categories")
    search_entry = ttk.Entry(bar, textvariable=q, font=("Segoe UI", 12))
    search_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
    categories = ["All categories"] + sorted({v["category"] for v in REG.values()})
    cat_box = ttk.Combobox(bar, textvariable=cat, values=categories, state="readonly", width=26)
    cat_box.pack(side="left")
    count_v = tk.StringVar()
    ttk.Label(win, textvariable=count_v, foreground=MUTED,
              font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=20, pady=(6, 0))
    # Colour-coded app list
    wrap = tk.Frame(win, bg="#2a3d6b", padx=1, pady=1); wrap.pack(fill="both", expand=True, padx=18, pady=10)
    lb = tk.Listbox(wrap, font=("Segoe UI", 11), bg=CARD, fg=FG, relief="flat", borderwidth=0,
                    activestyle="none", selectbackground="#2563eb", selectforeground="#ffffff",
                    highlightthickness=0)
    sb = ttk.Scrollbar(wrap, orient="vertical", command=lb.yview)
    lb.configure(yscrollcommand=sb.set); sb.pack(side="right", fill="y")
    lb.pack(fill="both", expand=True, side="left")
    shown = []
    def fill(names=None):
        nonlocal shown
        names = list(names) if names is not None else sorted(REG)
        if cat.get() != "All categories":
            names = [n for n in names if REG[n]["category"] == cat.get()]
        shown = names; lb.delete(0, "end")
        favs = load_state()["favorites"]
        for i, n in enumerate(names):
            c = REG[n]["category"]
            star = "★ " if n in favs else "   "
            lb.insert("end", f"{star}{CATEGORY_ICONS.get(c, '✦')}  {n}   —   {c}   •   "
                             f"{', '.join(REG[n]['modules'][:3])}")
            lb.itemconfig(i, foreground=CATEGORY_COLOURS.get(c, FG) if i % 2 == 0 else FG,
                          background="#16213d" if i % 2 else CARD)
        count_v.set(f"Showing {len(names)} of {len(REG)} apps — double-click or press Enter to open")
    def selected():
        sel = lb.curselection()
        return shown[sel[0]] if sel and sel[0] < len(shown) else None
    def refresh(*_a): fill(search(q.get()))
    q.trace_add("write", refresh); cat_box.bind("<<ComboboxSelected>>", refresh)
    buttons = ttk.Frame(win, padding=(18, 2, 18, 8)); buttons.pack(fill="x")
    def open_selected():
        n = selected()
        if n: open_app(n); status.configure(text=f"●  Opening {n} …")
    def fav():
        n = selected()
        if n:
            s = load_state()
            s["favorites"] = [f for f in s["favorites"] if f != n] if n in s["favorites"] else s["favorites"] + [n]
            save_state(s); fill(search(q.get()))
    def show_favs():
        fill([n for n in sorted(REG) if n in load_state()["favorites"]])
    ttk.Button(buttons, text="▶  Open App", command=open_selected).pack(side="left", padx=(0, 8))
    ttk.Button(buttons, text="★  Toggle Favourite", style="Ghost.TButton", command=fav).pack(side="left", padx=(0, 8))
    ttk.Button(buttons, text="★  Favourites", style="Ghost.TButton", command=show_favs).pack(side="left", padx=(0, 8))
    ttk.Button(buttons, text="↻  Show All", style="Ghost.TButton",
               command=lambda: (q.set(""), cat.set("All categories"), fill())).pack(side="left")
    s = load_state()
    if s["recent"]:
        ttk.Label(win, text="🕘  Recent:  " + "   •   ".join(s["recent"][:5]),
                  foreground=MUTED).pack(anchor="w", padx=20, pady=(0, 8))
    status = tk.Label(win, text="●  Ready — all apps work fully offline, data stays on this computer",
                      bg=HEADER, fg="#bcd2ff", anchor="w", padx=18, pady=7)
    status.pack(fill="x", side="bottom")
    lb.bind("<Double-Button-1>", lambda e: open_selected())
    lb.bind("<Return>", lambda e: open_selected())
    win.bind("<Control-f>", lambda e: search_entry.focus_set())
    search_entry.focus_set(); fill(); win.mainloop()
if __name__ == "__main__":
    if "--list" in sys.argv:
        for n in sorted(REG): print(n, REG[n]["category"], ", ".join(REG[n]["modules"]))
    elif "--search" in sys.argv:
        print("\n".join(search(sys.argv[sys.argv.index("--search") + 1])))
    elif "--version" in sys.argv:
        print(VERSION, len(REG), "apps")
    else:
        main()
