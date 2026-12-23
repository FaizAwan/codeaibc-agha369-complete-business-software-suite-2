"""Phase 3: category/app specialized workflows for all 78 apps.

Design (honest): every app gets real, persisted specialized records with
status-transition validation and amount/balance calculations, plus
category/app-specific calculation & validation functions (recipe costing,
pharmacy expiry, school fees/marks, gym expiry, jewellery valuation, hotel
nights, courier COD, NGO funds, ...). This is a shared workflow engine
configured per app via Core/registry.json -- not 78 separately hand-coded
UIs. Deep visual tools (tooth-chart drawing, kitchen display board, IMEI
hardware scanner) are not claimed.
"""
import json, datetime, re
from .database import now

# ---------- status flows, chosen by module keyword ----------
FLOWS = [
    (("kitchen", "dine-in", "tables"), ["new", "preparing", "ready", "served", "paid", "cancelled"]),
    (("delivery", "parcels", "tracking", "routes", "challans"), ["booked", "picked_up", "in_transit", "delivered", "returned", "cancelled"]),
    (("appointment", "reservations", "bookings", "sessions", "visits", "schedules", "tokens", "queue", "waiting"), ["booked", "confirmed", "in_progress", "completed", "no_show", "cancelled"]),
    (("repair", "tickets", "faults", "service history", "installation", "maintenance"), ["received", "diagnosed", "approved", "in_repair", "ready", "delivered", "cancelled"]),
    (("orders", "custom orders", "stitching", "alterations", "production", "milling", "batches"), ["new", "in_progress", "quality_check", "ready", "delivered", "cancelled"]),
    (("memberships", "renewals", "subscriptions", "packages", "plans"), ["active", "expiring", "expired", "renewed", "cancelled"]),
    (("fees", "payments", "donations", "funds", "billing", "settlement", "commissions", "advances", "deposits"), ["pending", "partial", "paid", "overdue", "cancelled"]),
    (("exams", "tests", "results", "grading", "assessments", "report cards", "certificates"), ["scheduled", "conducted", "marked", "published"]),
    (("projects", "phases", "milestones", "events", "campaigns", "contracts", "agreements"), ["planned", "in_progress", "on_hold", "completed", "cancelled"]),
    (("samples", "prescriptions", "treatments", "referrals"), ["registered", "collected", "processing", "reported", "delivered"]),
    (("check-in", "rooms", "occupancy", "housekeeping", "fleet", "availability"), ["reserved", "checked_in", "checked_out", "cleaning", "available", "cancelled"]),
]
DEFAULT_FLOW = ["new", "in_progress", "completed", "cancelled"]

def flow_for(module):
    m = module.lower()
    for keys, flow in FLOWS:
        if any(k in m for k in keys):
            return flow
    return DEFAULT_FLOW

# ---------- pure calculations (unit-tested) ----------
def _num(v, name):
    try:
        v = float(v)
    except (TypeError, ValueError):
        raise ValueError(f"{name} must be a number")
    if v < 0:
        raise ValueError(f"{name} cannot be negative")
    return v

def recipe_cost(ingredients, servings=1, margin_percent=0):
    """ingredients: [(qty, unit_cost)] -> cost/serving and suggested price."""
    if servings <= 0: raise ValueError("servings must be > 0")
    total = sum(_num(q, "qty") * _num(c, "unit_cost") for q, c in ingredients)
    per = total / servings
    return {"total_cost": round(total, 2), "cost_per_serving": round(per, 2),
            "suggested_price": round(per * (1 + _num(margin_percent, "margin") / 100), 2)}

def food_cost_percent(ingredient_cost, sale_price):
    if sale_price <= 0: raise ValueError("sale_price must be > 0")
    return round(_num(ingredient_cost, "cost") / sale_price * 100, 2)

def split_bill(total, people):
    if people <= 0: raise ValueError("people must be > 0")
    return round(_num(total, "total") / people, 2)

def expiry_status(expiry_date, today=None, warn_days=30):
    """Pharmacy/cosmetics/superstore/bakery expiry check. Date: YYYY-MM-DD."""
    today = today or datetime.date.today()
    try:
        exp = datetime.date.fromisoformat(str(expiry_date)[:10])
    except ValueError:
        raise ValueError("expiry_date must be YYYY-MM-DD")
    days = (exp - today).days
    return {"days_left": days, "status": "expired" if days < 0 else "expiring_soon" if days <= warn_days else "ok"}

def batch_alerts(products, today=None, warn_days=30):
    """products: dicts with name/expiry/stock. Returns expired+expiring lists."""
    out = {"expired": [], "expiring_soon": []}
    for p in products:
        if not p.get("expiry"):
            continue
        s = expiry_status(p["expiry"], today, warn_days)
        if s["status"] in out:
            out[s["status"]].append({**p, **s})
    return out

def fee_status(total_fee, paid, due_date=None, today=None):
    total_fee, paid = _num(total_fee, "total_fee"), _num(paid, "paid")
    if paid > total_fee: raise ValueError("paid cannot exceed total fee")
    balance = round(total_fee - paid, 2)
    status = "paid" if balance == 0 else "partial" if paid > 0 else "pending"
    if balance > 0 and due_date:
        today = today or datetime.date.today()
        if datetime.date.fromisoformat(str(due_date)[:10]) < today:
            status = "overdue"
    return {"balance": balance, "status": status}

def attendance_percent(present, total_days):
    if total_days <= 0: raise ValueError("total_days must be > 0")
    if present > total_days: raise ValueError("present cannot exceed total days")
    return round(_num(present, "present") / total_days * 100, 2)

def grade(marks_obtained, total_marks):
    if total_marks <= 0: raise ValueError("total_marks must be > 0")
    pct = _num(marks_obtained, "marks") / total_marks * 100
    if pct > 100: raise ValueError("marks cannot exceed total")
    g = "A+" if pct >= 90 else "A" if pct >= 80 else "B" if pct >= 70 else "C" if pct >= 60 else "D" if pct >= 50 else "F"
    return {"percent": round(pct, 2), "grade": g, "pass": pct >= 40}

def mcq_score(answers, answer_key, marks_per_question=1, negative=0):
    if len(answers) != len(answer_key): raise ValueError("answers/key length mismatch")
    correct = sum(1 for a, k in zip(answers, answer_key) if str(a).strip().lower() == str(k).strip().lower())
    wrong = len(answers) - correct
    return {"correct": correct, "wrong": wrong,
            "score": round(correct * marks_per_question - wrong * negative, 2),
            "total": len(answer_key) * marks_per_question}

def membership_status(start_date, months, today=None, warn_days=7):
    """Gym/salon packages/car-wash subscriptions."""
    today = today or datetime.date.today()
    start = datetime.date.fromisoformat(str(start_date)[:10])
    if months <= 0: raise ValueError("months must be > 0")
    y = start.year + (start.month - 1 + int(months)) // 12
    m = (start.month - 1 + int(months)) % 12 + 1
    import calendar
    end = datetime.date(y, m, min(start.day, calendar.monthrange(y, m)[1]))
    days = (end - today).days
    return {"expiry_date": end.isoformat(), "days_left": days,
            "status": "expired" if days < 0 else "expiring" if days <= warn_days else "active"}

def commission(amount, percent):
    return round(_num(amount, "amount") * _num(percent, "percent") / 100, 2)

def jewellery_value(weight_grams, rate_per_gram, making_percent=0, stone_value=0, karat=22):
    if not (1 <= karat <= 24): raise ValueError("karat must be 1-24")
    metal = _num(weight_grams, "weight") * _num(rate_per_gram, "rate") * karat / 24
    making = metal * _num(making_percent, "making_percent") / 100
    return {"metal_value": round(metal, 2), "making_charges": round(making, 2),
            "total": round(metal + making + _num(stone_value, "stone_value"), 2)}

def fabric_sale(roll_length_m, cut_m, price_per_m, wastage_m=0):
    if cut_m + wastage_m > roll_length_m: raise ValueError("cut + wastage exceeds roll length")
    return {"amount": round(_num(cut_m, "cut") * _num(price_per_m, "price"), 2),
            "remaining_m": round(roll_length_m - cut_m - wastage_m, 3)}

def area_sale(length_ft, width_ft, price_per_sqft, wastage_percent=0):
    area = _num(length_ft, "length") * _num(width_ft, "width")
    billable = area * (1 + _num(wastage_percent, "wastage") / 100)
    return {"area_sqft": round(area, 2), "billable_sqft": round(billable, 2),
            "amount": round(billable * _num(price_per_sqft, "price"), 2)}

def hotel_bill(checkin, checkout, rate_per_night, extras=0, advance=0):
    ci = datetime.date.fromisoformat(str(checkin)[:10]); co = datetime.date.fromisoformat(str(checkout)[:10])
    nights = (co - ci).days
    if nights <= 0: raise ValueError("checkout must be after checkin")
    total = nights * _num(rate_per_night, "rate") + _num(extras, "extras")
    return {"nights": nights, "total": round(total, 2), "balance": round(total - _num(advance, "advance"), 2)}

def occupancy_percent(occupied_rooms, total_rooms):
    if total_rooms <= 0: raise ValueError("total_rooms must be > 0")
    if occupied_rooms > total_rooms: raise ValueError("occupied cannot exceed total")
    return round(occupied_rooms / total_rooms * 100, 2)

def rental_bill(days, rate_per_day, deposit=0, damage=0, fuel_charges=0):
    if days <= 0: raise ValueError("days must be > 0")
    total = days * _num(rate_per_day, "rate") + _num(damage, "damage") + _num(fuel_charges, "fuel")
    return {"total": round(total, 2), "deposit": deposit, "refundable": round(_num(deposit, "deposit") - _num(damage, "damage"), 2)}

def courier_bill(weight_kg, base_rate, per_kg_rate, cod_amount=0, cod_percent=0):
    charge = _num(base_rate, "base") + max(0.0, _num(weight_kg, "weight") - 1) * _num(per_kg_rate, "per_kg")
    cod_fee = _num(cod_amount, "cod") * _num(cod_percent, "cod_percent") / 100
    return {"delivery_charge": round(charge, 2), "cod_fee": round(cod_fee, 2),
            "collect_from_receiver": round(_num(cod_amount, "cod") + charge + cod_fee, 2)}

def validate_imei(imei):
    """Mobile repair/phone shop: 15 digits + Luhn check."""
    s = re.sub(r"\D", "", str(imei))
    if len(s) != 15:
        return {"valid": False, "reason": "IMEI must be 15 digits"}
    total = 0
    for i, ch in enumerate(s):
        d = int(ch)
        if i % 2 == 1:
            d *= 2
            if d > 9: d -= 9
        total += d
    return {"valid": total % 10 == 0, "reason": "" if total % 10 == 0 else "Luhn check failed"}

def repair_estimate(parts, labour=0, advance=0):
    """parts: [(name, qty, price)]"""
    parts_total = sum(_num(q, "qty") * _num(p, "price") for _n, q, p in parts)
    total = parts_total + _num(labour, "labour")
    return {"parts_total": round(parts_total, 2), "total": round(total, 2),
            "balance": round(total - _num(advance, "advance"), 2)}

def real_estate_commission(deal_amount, percent, split_percent_agent=50):
    total = commission(deal_amount, percent)
    return {"commission": total, "agent_share": round(total * split_percent_agent / 100, 2),
            "agency_share": round(total * (100 - split_percent_agent) / 100, 2)}

def project_costing(materials, labour=0, overhead_percent=0, margin_percent=0):
    mat = sum(_num(q, "qty") * _num(p, "price") for _n, q, p in materials)
    base = mat + _num(labour, "labour")
    total = base * (1 + _num(overhead_percent, "overhead") / 100)
    return {"materials": round(mat, 2), "cost": round(total, 2),
            "quote": round(total * (1 + _num(margin_percent, "margin") / 100), 2)}

def bom_cost(components, qty_produced=1, wastage_percent=0):
    if qty_produced <= 0: raise ValueError("qty_produced must be > 0")
    per = sum(_num(q, "qty") * _num(p, "price") for _n, q, p in components)
    return {"cost_per_unit": round(per * (1 + _num(wastage_percent, "wastage") / 100), 2),
            "total_cost": round(per * qty_produced * (1 + _num(wastage_percent, "wastage") / 100), 2)}

def production_yield(input_qty, output_qty):
    if input_qty <= 0: raise ValueError("input must be > 0")
    if output_qty > input_qty: raise ValueError("output cannot exceed input")
    return {"yield_percent": round(output_qty / input_qty * 100, 2),
            "wastage": round(input_qty - output_qty, 3)}

def milk_egg_production(records):
    """records: [(date, qty)] -> total/average (poultry & dairy)."""
    if not records: return {"total": 0, "average": 0, "days": 0}
    total = sum(_num(q, "qty") for _d, q in records)
    return {"total": round(total, 2), "average": round(total / len(records), 2), "days": len(records)}

def bottle_deposit(bottles_out, bottles_returned, deposit_per_bottle):
    if bottles_returned > bottles_out: raise ValueError("returned cannot exceed issued")
    pending = bottles_out - bottles_returned
    return {"pending_bottles": pending, "deposit_held": round(pending * _num(deposit_per_bottle, "deposit"), 2)}

def token_queue(tokens):
    """Doctor token booking: tokens=[{token,status}] -> next waiting."""
    waiting = [t for t in tokens if t.get("status") in ("booked", "confirmed", "waiting")]
    waiting.sort(key=lambda t: t.get("token", 0))
    return {"waiting_count": len(waiting), "next_token": waiting[0].get("token") if waiting else None}

def lab_result_flag(value, ref_low, ref_high):
    v = float(value)
    return "low" if v < ref_low else "high" if v > ref_high else "normal"

def donation_summary(donations):
    """donations: [{amount, restricted:bool, fund}] NGO fund tracking."""
    total = sum(_num(d["amount"], "amount") for d in donations)
    restricted = sum(_num(d["amount"], "amount") for d in donations if d.get("restricted"))
    by_fund = {}
    for d in donations:
        by_fund[d.get("fund", "General")] = by_fund.get(d.get("fund", "General"), 0) + float(d["amount"])
    return {"total": round(total, 2), "restricted": round(restricted, 2),
            "unrestricted": round(total - restricted, 2), "by_fund": by_fund}

def paint_mix(base_litres, tint_ml_per_litre, price_per_litre, tint_price_per_ml=0):
    tint_ml = _num(base_litres, "litres") * _num(tint_ml_per_litre, "tint")
    return {"tint_ml": round(tint_ml, 2),
            "total": round(base_litres * price_per_litre + tint_ml * tint_price_per_ml, 2)}

def wholesale_price(retail_price, dealer_discount_percent, qty=1, bulk_discount_percent=0):
    unit = _num(retail_price, "price") * (1 - _num(dealer_discount_percent, "discount") / 100)
    unit *= (1 - _num(bulk_discount_percent, "bulk") / 100)
    return {"unit_price": round(unit, 2), "total": round(unit * qty, 2)}

def credit_check(balance, credit_limit, new_amount):
    if balance + new_amount > credit_limit:
        return {"allowed": False, "exceeds_by": round(balance + new_amount - credit_limit, 2)}
    return {"allowed": True, "remaining": round(credit_limit - balance - new_amount, 2)}

def solar_quote(panels, panel_watt, panel_price, inverter_price=0, installation=0):
    kw = panels * panel_watt / 1000
    total = panels * _num(panel_price, "panel_price") + _num(inverter_price, "inverter") + _num(installation, "installation")
    return {"capacity_kw": round(kw, 2), "total": round(total, 2)}

def event_quote(guests, per_head_rate, hall_charges=0, extras=0, advance=0):
    if guests <= 0: raise ValueError("guests must be > 0")
    total = guests * _num(per_head_rate, "rate") + _num(hall_charges, "hall") + _num(extras, "extras")
    return {"total": round(total, 2), "balance": round(total - _num(advance, "advance"), 2)}

def measurements_valid(measurements, required):
    missing = [r for r in required if not measurements.get(r)]
    return {"valid": not missing, "missing": missing}

# app -> calculation helpers exposed for that app (registry-driven)
CALC_BY_CATEGORY = {
    "FoodAndHospitality": ["recipe_cost", "food_cost_percent", "split_bill", "event_quote", "production_yield", "milk_egg_production", "bottle_deposit"],
    "FashionAndLifestyle": ["jewellery_value", "fabric_sale", "area_sale", "measurements_valid", "expiry_status"],
    "HealthAndMedical": ["expiry_status", "batch_alerts", "token_queue", "lab_result_flag", "fee_status"],
    "Education": ["fee_status", "attendance_percent", "grade", "mcq_score"],
    "PropertyAndConstruction": ["real_estate_commission", "project_costing", "area_sale", "event_quote"],
    "RepairAndServices": ["repair_estimate", "validate_imei", "commission", "membership_status"],
    "RetailAndTrade": ["expiry_status", "batch_alerts", "wholesale_price", "credit_check", "paint_mix", "validate_imei"],
    "TravelAndEvents": ["hotel_bill", "occupancy_percent", "rental_bill", "courier_bill", "event_quote", "fee_status"],
    "OtherBusinesses": ["membership_status", "commission", "donation_summary", "bom_cost", "project_costing", "fee_status"],
}
CALC_FUNCS = {n: globals()[n] for names in CALC_BY_CATEGORY.values() for n in names}

SCHEMA = """
CREATE TABLE IF NOT EXISTS spec_records(
 id INTEGER PRIMARY KEY, module TEXT, title TEXT, status TEXT,
 amount REAL DEFAULT 0, paid REAL DEFAULT 0, due_date TEXT,
 data TEXT, created_at TEXT, updated_at TEXT);
CREATE INDEX IF NOT EXISTS idx_spec_module ON spec_records(module);
CREATE INDEX IF NOT EXISTS idx_spec_status ON spec_records(status);
"""

class SpecializedService:
    """Persisted specialized workflow records for one business app."""
    def __init__(self, engine, app_name, category, modules):
        self.engine, self.app, self.category, self.modules = engine, app_name, category, list(modules)
        self.db = engine.db
        self.db.conn.executescript(SCHEMA); self.db.conn.commit()

    def calculators(self):
        return CALC_BY_CATEGORY.get(self.category, [])

    def calculate(self, name, *args, **kwargs):
        if name not in self.calculators():
            raise ValueError(f"{name} is not a calculator for {self.category}; available: {self.calculators()}")
        return CALC_FUNCS[name](*args, **kwargs)

    def create(self, module, title, amount=0, paid=0, due_date=None, data=None, status=None):
        if module not in self.modules:
            raise ValueError(f"Module '{module}' not in {self.app} modules: {self.modules}")
        amount, paid = _num(amount, "amount"), _num(paid, "paid")
        if paid > amount and amount > 0:
            raise ValueError("paid cannot exceed amount")
        flow = flow_for(module)
        status = status or flow[0]
        if status not in flow:
            raise ValueError(f"Status '{status}' not in flow {flow}")
        # app-specific validation hooks
        data = data or {}
        if "imei" in data:
            v = validate_imei(data["imei"])
            if not v["valid"]:
                raise ValueError(f"Invalid IMEI: {v['reason']}")
        if "expiry" in data:
            expiry_status(data["expiry"])  # raises on bad date
        cur = self.db.conn.execute(
            "INSERT INTO spec_records(module,title,status,amount,paid,due_date,data,created_at,updated_at) VALUES(?,?,?,?,?,?,?,?,?)",
            (module, title, status, amount, paid, due_date, json.dumps(data), now(), now()))
        self.db.conn.commit(); self.db.audit("spec_create", f"{self.app}:{module}:{title}")
        return cur.lastrowid

    def transition(self, record_id, new_status, paid=None):
        r = self.get(record_id)
        flow = flow_for(r["module"])
        if new_status not in flow:
            raise ValueError(f"Status '{new_status}' not in flow {flow}")
        cur_idx, new_idx = flow.index(r["status"]), flow.index(new_status)
        terminal = {"cancelled", "no_show", "returned"}
        # forward-only, except terminal states reachable from anywhere non-terminal
        if new_status not in terminal and new_idx < cur_idx:
            raise ValueError(f"Cannot move backward {r['status']} -> {new_status}")
        if r["status"] in terminal:
            raise ValueError(f"Record is {r['status']} (terminal)")
        if paid is not None:
            paid = _num(paid, "paid")
            if r["amount"] > 0 and paid > r["amount"]:
                raise ValueError("paid cannot exceed amount")
            self.db.conn.execute("UPDATE spec_records SET status=?,paid=?,updated_at=? WHERE id=?",
                                 (new_status, paid, now(), record_id))
        else:
            self.db.conn.execute("UPDATE spec_records SET status=?,updated_at=? WHERE id=?",
                                 (new_status, now(), record_id))
        self.db.conn.commit(); self.db.audit("spec_transition", f"{record_id}:{r['status']}->{new_status}")
        return self.get(record_id)

    def get(self, record_id):
        r = self.db.conn.execute("SELECT * FROM spec_records WHERE id=?", (record_id,)).fetchone()
        if not r: raise ValueError(f"Record {record_id} not found")
        d = dict(r); d["data"] = json.loads(d["data"] or "{}")
        d["balance"] = round(d["amount"] - d["paid"], 2)
        return d

    def list(self, module=None, status=None):
        q, args = "SELECT * FROM spec_records WHERE 1=1", []
        if module: q += " AND module=?"; args.append(module)
        if status: q += " AND status=?"; args.append(status)
        out = []
        for r in self.db.conn.execute(q + " ORDER BY id", args):
            d = dict(r); d["data"] = json.loads(d["data"] or "{}")
            d["balance"] = round(d["amount"] - d["paid"], 2); out.append(d)
        return out

    def summary(self):
        rows = self.list()
        by_status, by_module = {}, {}
        for r in rows:
            by_status[r["status"]] = by_status.get(r["status"], 0) + 1
            by_module[r["module"]] = by_module.get(r["module"], 0) + 1
        return {"app": self.app, "category": self.category, "total_records": len(rows),
                "by_status": by_status, "by_module": by_module,
                "amount_total": round(sum(r["amount"] for r in rows), 2),
                "paid_total": round(sum(r["paid"] for r in rows), 2),
                "balance_total": round(sum(r["balance"] for r in rows), 2)}

    def alerts(self, today=None):
        """Overdue balances, due-soon records, product expiry + low stock."""
        today = today or datetime.date.today()
        out = {"overdue": [], "due_soon": [], "expired_products": [], "expiring_products": [], "low_stock": []}
        for r in self.list():
            if r["balance"] > 0 and r["due_date"]:
                due = datetime.date.fromisoformat(str(r["due_date"])[:10])
                if due < today: out["overdue"].append(r)
                elif (due - today).days <= 7: out["due_soon"].append(r)
        prods = [dict(p) for p in self.db.conn.execute("SELECT * FROM products")]
        ba = batch_alerts(prods, today)
        out["expired_products"], out["expiring_products"] = ba["expired"], ba["expiring_soon"]
        out["low_stock"] = [p for p in prods if p["stock"] <= p["min_stock"]]
        return out
