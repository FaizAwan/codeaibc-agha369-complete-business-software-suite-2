"""Offline UI localization: English, Roman Urdu, Urdu script.

Labels only (data stays as entered). Urdu script rendering depends on the
OS font; Roman Urdu is provided as the always-readable fallback.
"""
LANGUAGES = ("en", "roman", "ur")
LANG_NAMES = {"en": "English", "roman": "Roman Urdu", "ur": "اردو (Urdu)"}

STRINGS = {
    # key: (english, roman urdu, urdu script)
    "dashboard": ("Dashboard", "Dashboard", "ڈیش بورڈ"),
    "customers": ("Customers", "Gahak", "گاہک"),
    "suppliers": ("Suppliers", "Supplier", "سپلائر"),
    "inventory": ("Inventory", "Stock / Inventory", "اسٹاک"),
    "pos": ("POS / Sale", "Sale / Billing", "فروخت"),
    "accounting": ("Accounting", "Hisaab Kitaab", "حساب کتاب"),
    "employees": ("Employees & Attendance", "Mulazim aur Hazri", "ملازمین اور حاضری"),
    "reports": ("Reports", "Reports", "رپورٹس"),
    "refresh": ("Refresh", "Dobara Dekhen", "تازہ کریں"),
    "add": ("Add", "Shamil Karen", "شامل کریں"),
    "list": ("List", "Fehrist", "فہرست"),
    "name": ("Name", "Naam", "نام"),
    "phone": ("Phone", "Phone Number", "فون نمبر"),
    "product": ("Product", "Cheez / Product", "پروڈکٹ"),
    "price": ("Price", "Qeemat", "قیمت"),
    "stock": ("Stock", "Stock", "اسٹاک"),
    "qty": ("Qty", "Tadaad", "تعداد"),
    "paid": ("Paid", "Ada Kiya", "ادا کیا"),
    "amount": ("Amount", "Raqam", "رقم"),
    "title": ("Title", "Unwaan", "عنوان"),
    "due_date": ("Due date (YYYY-MM-DD)", "Aakhri Tareekh", "آخری تاریخ"),
    "status": ("Status", "Halat", "حالت"),
    "create_sale": ("Create Sale + Invoice", "Sale Karen + Bill", "فروخت + بل"),
    "add_record": ("Add Record", "Record Shamil Karen", "ریکارڈ شامل کریں"),
    "change_status": ("Change Status", "Halat Badlen", "حالت بدلیں"),
    "record_id": ("Record ID", "Record Number", "ریکارڈ نمبر"),
    "summary": ("Summary", "Khulasa", "خلاصہ"),
    "export_pdf": ("Export PDF", "PDF Nikalen", "پی ڈی ایف"),
    "export_xlsx": ("Export Excel (.xlsx)", "Excel Nikalen", "ایکسل"),
    "export_csv": ("Export CSV", "CSV Nikalen", "سی ایس وی"),
    "backup": ("Backup Database", "Backup Banayen", "بیک اپ"),
    "barcode": ("Barcode Label", "Barcode Label", "بارکوڈ لیبل"),
    "language": ("Language", "Zubaan", "زبان"),
    "dark_mode": ("Dark Mode", "Dark Mode", "ڈارک موڈ"),
    "light_mode": ("Light Mode", "Light Mode", "لائٹ موڈ"),
    "trial_balance": ("Trial Balance", "Trial Balance", "ٹرائل بیلنس"),
    "journal": ("Journal Entries", "Roznamcha", "روزنامچہ"),
    "debit": ("Debit", "Debit", "ڈیبٹ"),
    "credit": ("Credit", "Credit", "کریڈٹ"),
    "account": ("Account", "Khaata", "کھاتہ"),
    "post_entry": ("Post Entry", "Entry Darj Karen", "اندراج کریں"),
    "attendance": ("Attendance", "Hazri", "حاضری"),
    "present": ("Present", "Hazir", "حاضر"),
    "absent": ("Absent", "Ghair Hazir", "غیر حاضر"),
    "leave": ("Leave", "Chhutti", "چھٹی"),
    "mark_attendance": ("Mark Attendance", "Hazri Lagayen", "حاضری لگائیں"),
    "employee_id": ("Employee ID", "Mulazim Number", "ملازم نمبر"),
    "date": ("Date (YYYY-MM-DD)", "Tareekh", "تاریخ"),
    "salary": ("Salary", "Tankhwah", "تنخواہ"),
    "role": ("Role", "Ohda", "عہدہ"),
    "alerts": ("Alerts", "Alerts", "انتباہ"),
    "balance": ("Balance", "Baqaya", "بقایا"),
    "no_records": ("No records yet.", "Abhi koi record nahi.", "ابھی کوئی ریکارڈ نہیں۔"),
    "saved": ("Saved", "Save Ho Gaya", "محفوظ ہو گیا"),
    "calculators": ("Calculators", "Calculator", "کیلکولیٹر"),
}

def t(key, lang="en"):
    """Translate key; falls back to English, then the key itself."""
    if lang not in LANGUAGES:
        lang = "en"
    row = STRINGS.get(key)
    if not row:
        return key
    return row[LANGUAGES.index(lang)]

def all_keys():
    return sorted(STRINGS)
