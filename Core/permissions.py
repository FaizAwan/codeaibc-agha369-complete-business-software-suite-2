"""Role-based permissions (Phase 4 security)."""
ROLES = {
    "admin": {"*"},
    "manager": {"dashboard", "customers", "suppliers", "inventory", "pos", "purchases",
                "expenses", "reports", "specialized", "backup", "employees"},
    "cashier": {"dashboard", "customers", "inventory.view", "pos", "specialized.view"},
    "employee": {"dashboard", "specialized.view", "inventory.view"},
}
class PermissionDenied(Exception):
    pass
def can(role, action):
    perms = ROLES.get(role, set())
    if "*" in perms or action in perms:
        return True
    # "inventory" grants "inventory.view" etc.
    return any(action.startswith(p + ".") for p in perms)
def require(role, action):
    if not can(role, action):
        raise PermissionDenied(f"Role '{role}' cannot perform '{action}'")
    return True
def role_of(db, username):
    r = db.conn.execute("SELECT role FROM users WHERE username=?", (username,)).fetchone()
    return r[0] if r else None
