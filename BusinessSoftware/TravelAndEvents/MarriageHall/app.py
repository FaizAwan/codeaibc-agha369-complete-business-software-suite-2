import os, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(__file__),"..","..",".."))
from Core.engine import BusinessEngine
from Core.specialized import SpecializedService
CONFIG=json.load(open(os.path.join(os.path.dirname(__file__),"config.json")))
def get_engine(db_path=None):
    db_path=db_path or os.path.join(os.path.dirname(__file__),"data.db")
    return BusinessEngine(db_path, CONFIG["name"])
def get_specialized(engine=None):
    engine=engine or get_engine()
    return SpecializedService(engine, CONFIG["name"], CONFIG["category"], CONFIG["specialized_modules"])
if __name__=="__main__":
    e=get_engine(); sp=get_specialized(e)
    if "--gui" in sys.argv:
        from Core.gui import run_gui; run_gui(e, CONFIG, sp)
    else:
        print(CONFIG["name"],"modules:",", ".join(CONFIG["specialized_modules"]))
        print("calculators:",", ".join(sp.calculators()))
        print(e.dashboard()); print(sp.summary())
        print("Run with --gui for the desktop application.")
