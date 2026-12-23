"""Main Launcher: search, favourites, recent, open any of the 78 apps (offline)."""
import json, os, sys, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__))
REG = json.load(open(os.path.join(ROOT, "Core", "registry.json")))
STATE = os.path.join(ROOT, "LocalDatabase", "launcher_state.json")
VERSION = "1.0.0"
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
    win = tk.Tk(); win.title(f"Complete Business Software Suite v{VERSION} (Offline)"); win.geometry("720x560")
    ttk.Label(win, text="Select business software (double-click to open)").pack(pady=6)
    q = tk.StringVar(); ttk.Entry(win, textvariable=q, width=50).pack()
    lb = tk.Listbox(win, width=80, height=24); lb.pack(fill="both", expand=True)
    def fill(names=None):
        lb.delete(0, "end")
        for n in (names if names is not None else sorted(REG)):
            star = "* " if n in load_state()["favorites"] else ""
            lb.insert("end", f"{star}{n} ({REG[n]['category']}) - {', '.join(REG[n]['modules'][:3])}")
    def selected():
        sel = lb.curselection()
        return lb.get(sel[0]).replace("* ", "").split(" (")[0] if sel else None
    ttk.Button(win, text="Search", command=lambda: fill(search(q.get()))).pack(side="left")
    ttk.Button(win, text="Show All", command=lambda: fill()).pack(side="left")
    def fav():
        n = selected()
        if n:
            s = load_state()
            s["favorites"] = [f for f in s["favorites"] if f != n] if n in s["favorites"] else s["favorites"] + [n]
            save_state(s); fill()
    ttk.Button(win, text="Toggle Favourite", command=fav).pack(side="left")
    ttk.Button(win, text="Open", command=lambda: selected() and open_app(selected())).pack(side="left")
    lb.bind("<Double-Button-1>", lambda e: selected() and open_app(selected()))
    s = load_state()
    if s["recent"]: ttk.Label(win, text="Recent: " + ", ".join(s["recent"][:5])).pack()
    fill(); win.mainloop()
if __name__ == "__main__":
    if "--list" in sys.argv:
        for n in sorted(REG): print(n, REG[n]["category"], ", ".join(REG[n]["modules"]))
    elif "--search" in sys.argv:
        print("\n".join(search(sys.argv[sys.argv.index("--search") + 1])))
    elif "--version" in sys.argv:
        print(VERSION, len(REG), "apps")
    else:
        main()
