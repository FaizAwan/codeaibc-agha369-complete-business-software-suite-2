
import sqlite3, os, hashlib, secrets, json, shutil, datetime
SCHEMA="""
CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY,username TEXT UNIQUE,password_hash TEXT,salt TEXT,role TEXT DEFAULT 'admin');
CREATE TABLE IF NOT EXISTS customers(id INTEGER PRIMARY KEY,name TEXT,phone TEXT,address TEXT,balance REAL DEFAULT 0);
CREATE TABLE IF NOT EXISTS suppliers(id INTEGER PRIMARY KEY,name TEXT,phone TEXT,balance REAL DEFAULT 0);
CREATE TABLE IF NOT EXISTS products(id INTEGER PRIMARY KEY,name TEXT,category TEXT,sku TEXT UNIQUE,purchase_price REAL,sale_price REAL,stock REAL DEFAULT 0,min_stock REAL DEFAULT 0,expiry TEXT);
CREATE TABLE IF NOT EXISTS sales(id INTEGER PRIMARY KEY,invoice_no TEXT UNIQUE,customer_id INTEGER,total REAL,discount REAL DEFAULT 0,tax REAL DEFAULT 0,paid REAL DEFAULT 0,created_at TEXT);
CREATE TABLE IF NOT EXISTS sale_items(id INTEGER PRIMARY KEY,sale_id INTEGER,product_id INTEGER,qty REAL,price REAL);
CREATE TABLE IF NOT EXISTS purchases(id INTEGER PRIMARY KEY,supplier_id INTEGER,total REAL,paid REAL DEFAULT 0,created_at TEXT);
CREATE TABLE IF NOT EXISTS purchase_items(id INTEGER PRIMARY KEY,purchase_id INTEGER,product_id INTEGER,qty REAL,price REAL);
CREATE TABLE IF NOT EXISTS expenses(id INTEGER PRIMARY KEY,title TEXT,amount REAL,created_at TEXT);
CREATE TABLE IF NOT EXISTS employees(id INTEGER PRIMARY KEY,name TEXT,role TEXT,salary REAL);
CREATE TABLE IF NOT EXISTS audit_log(id INTEGER PRIMARY KEY,action TEXT,detail TEXT,created_at TEXT);
CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY,value TEXT);
CREATE TABLE IF NOT EXISTS records(id INTEGER PRIMARY KEY,module TEXT,title TEXT,data TEXT,created_at TEXT);
CREATE TABLE IF NOT EXISTS accounts(id INTEGER PRIMARY KEY,code TEXT UNIQUE,name TEXT,type TEXT);
CREATE TABLE IF NOT EXISTS journal_entries(id INTEGER PRIMARY KEY,entry_date TEXT,memo TEXT,source TEXT,created_at TEXT);
CREATE TABLE IF NOT EXISTS journal_lines(id INTEGER PRIMARY KEY,entry_id INTEGER REFERENCES journal_entries(id),account_id INTEGER REFERENCES accounts(id),debit REAL DEFAULT 0,credit REAL DEFAULT 0);
CREATE TABLE IF NOT EXISTS attendance(id INTEGER PRIMARY KEY,employee_id INTEGER REFERENCES employees(id),att_date TEXT,status TEXT,check_in TEXT,check_out TEXT,note TEXT,UNIQUE(employee_id,att_date));
"""
def now(): return datetime.datetime.now().isoformat(timespec="seconds")
class Database:
    def __init__(self,path):
        os.makedirs(os.path.dirname(os.path.abspath(path)),exist_ok=True)
        self.path=path; self.conn=sqlite3.connect(path); self.conn.row_factory=sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys=ON"); self.conn.executescript(SCHEMA); self.conn.commit()
    def audit(self,action,detail=""):
        self.conn.execute("INSERT INTO audit_log(action,detail,created_at) VALUES(?,?,?)",(action,detail,now())); self.conn.commit()
    def backup(self,dest):
        os.makedirs(os.path.dirname(os.path.abspath(dest)),exist_ok=True); self.conn.commit(); shutil.copyfile(self.path,dest); return dest
    def restore(self,src):
        self.conn.close(); shutil.copyfile(src,self.path); self.__init__(self.path)
    def set_setting(self,k,v):
        self.conn.execute("INSERT OR REPLACE INTO settings VALUES(?,?)",(k,str(v))); self.conn.commit()
    def get_setting(self,k,default=None):
        r=self.conn.execute("SELECT value FROM settings WHERE key=?",(k,)).fetchone(); return r[0] if r else default
class Auth:
    def __init__(self,db): self.db=db
    def create_user(self,username,password,role="admin"):
        salt=secrets.token_hex(16); h=hashlib.pbkdf2_hmac("sha256",password.encode(),bytes.fromhex(salt),100000).hex()
        self.db.conn.execute("INSERT INTO users(username,password_hash,salt,role) VALUES(?,?,?,?)",(username,h,salt,role)); self.db.conn.commit(); self.db.audit("create_user",username)
    def verify(self,username,password):
        r=self.db.conn.execute("SELECT * FROM users WHERE username=?",(username,)).fetchone()
        if not r: return False
        h=hashlib.pbkdf2_hmac("sha256",password.encode(),bytes.fromhex(r["salt"]),100000).hex()
        ok=secrets.compare_digest(h,r["password_hash"])
        if ok: self.db.audit("login",username)
        return ok
