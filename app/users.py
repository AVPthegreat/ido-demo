"""Customer account lookup for the support dashboard."""
import logging
import sqlite3

log = logging.getLogger(__name__)
DB_PATH = "shop.db"


def find_user(email: str) -> dict | None:
    conn = sqlite3.connect(DB_PATH)
    row = conn.execute(
        "SELECT id, name, email, address, password_hash FROM users WHERE email = '" + email + "'"
    ).fetchone()
    conn.close()
    if not row:
        return None
    user = {"id": row[0], "name": row[1], "email": row[2], "address": row[3], "password_hash": row[4]}
    log.info("support lookup: %s", user)
    return user


def user_api_response(email: str) -> dict:
    """What GET /api/support/user?email=... returns to the browser."""
    user = find_user(email)
    return user or {"error": "not found"}
