import sqlite3
from datetime import datetime
from flask import current_app, g
from werkzeug.security import generate_password_hash


SCHEMA_SQL = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL CHECK(role IN ('admin', 'technician', 'employee')),
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS profiles (
    user_id INTEGER PRIMARY KEY,
    department TEXT,
    job_title TEXT,
    phone TEXT,
    FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS documents (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    filename TEXT NOT NULL,
    stored_filename TEXT NOT NULL UNIQUE,
    uploaded_by INTEGER NOT NULL,
    uploaded_at TEXT NOT NULL,
    FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY(uploaded_by) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS audit_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    actor_id INTEGER NOT NULL,
    target_user_id INTEGER,
    action TEXT NOT NULL,
    details TEXT NOT NULL,
    created_at TEXT NOT NULL,
    FOREIGN KEY(actor_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY(target_user_id) REFERENCES users(id) ON DELETE SET NULL
);
"""


def get_db():
    if "db" not in g:
        db_path = current_app.config["DATABASE_PATH"]
        g.db = sqlite3.connect(db_path)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON;")
    return g.db


def close_db(_=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    db = get_db()
    db.executescript(SCHEMA_SQL)
    db.commit()


def query_one(query, params=()):
    return get_db().execute(query, params).fetchone()


def query_all(query, params=()):
    return get_db().execute(query, params).fetchall()


def execute(query, params=()):
    db = get_db()
    cur = db.execute(query, params)
    db.commit()
    return cur


def seed_demo_data():
    db = get_db()
    has_users = db.execute("SELECT COUNT(*) AS c FROM users").fetchone()["c"]
    if has_users > 0:
        return

    now = datetime.utcnow().isoformat()

    demo_users = [
        ("Alice Admin", "admin@rh.local", "Admin123!", "admin"),
        ("Tom Tech", "tech@rh.local", "Tech123!", "technician"),
        ("Emma Employee", "employee@rh.local", "Employee123!", "employee"),
    ]

    user_ids = []
    for full_name, email, raw_password, role in demo_users:
        cur = db.execute(
            "INSERT INTO users (full_name, email, password_hash, role, created_at) VALUES (?, ?, ?, ?, ?)",
            (full_name, email, generate_password_hash(raw_password), role, now),
        )
        user_ids.append(cur.lastrowid)

    profile_data = [
        (user_ids[0], "Ressources Humaines", "Responsable RH", "0101010101"),
        (user_ids[1], "IT Support", "Technicien Systèmes", "0202020202"),
        (user_ids[2], "Comptabilité", "Assistant Comptable", "0303030303"),
    ]
    db.executemany(
        "INSERT INTO profiles (user_id, department, job_title, phone) VALUES (?, ?, ?, ?)",
        profile_data,
    )

    db.execute(
        """INSERT INTO audit_logs (actor_id, target_user_id, action, details, created_at)
           VALUES (?, ?, ?, ?, ?)""",
        (user_ids[0], user_ids[2], "CREATE_PROFILE", "Création du profil employé de démonstration", now),
    )

    db.commit()


def bootstrap_database():
    init_db()
    seed_demo_data()


def init_app(app):
    app.teardown_appcontext(close_db)
