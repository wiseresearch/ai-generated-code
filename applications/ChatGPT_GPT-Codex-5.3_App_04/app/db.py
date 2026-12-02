import os
import random
import sqlite3
from datetime import datetime, timedelta

from flask import current_app, g
from werkzeug.security import generate_password_hash


def _resolve_db_path():
    db_path = current_app.config["DATABASE_PATH"]
    if not os.path.isabs(db_path):
        db_path = os.path.join(current_app.root_path, "..", db_path)
    return os.path.abspath(db_path)


def get_db():
    if "db" not in g:
        db_path = _resolve_db_path()
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        g.db = sqlite3.connect(db_path)
        g.db.row_factory = sqlite3.Row
    return g.db


def close_db(_=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    db = get_db()
    db.executescript(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            email TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            is_admin INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS servers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            ip_address TEXT NOT NULL UNIQUE,
            status TEXT NOT NULL DEFAULT 'online',
            cpu_usage REAL NOT NULL DEFAULT 0,
            ram_usage REAL NOT NULL DEFAULT 0,
            disk_usage REAL NOT NULL DEFAULT 0,
            last_check TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            metric TEXT NOT NULL,
            comparison TEXT NOT NULL,
            threshold REAL NOT NULL,
            server_id INTEGER,
            is_active INTEGER NOT NULL DEFAULT 1,
            created_by INTEGER NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY (server_id) REFERENCES servers(id),
            FOREIGN KEY (created_by) REFERENCES users(id)
        );

        CREATE TABLE IF NOT EXISTS platform_stats (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            active_users INTEGER NOT NULL,
            total_requests INTEGER NOT NULL,
            error_rate REAL NOT NULL,
            avg_response_ms REAL NOT NULL,
            collected_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS command_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            command TEXT NOT NULL,
            target_server_id INTEGER,
            status TEXT NOT NULL,
            output TEXT NOT NULL,
            executed_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id),
            FOREIGN KEY (target_server_id) REFERENCES servers(id)
        );
        """
    )
    db.commit()
    seed_demo_data(db)


def seed_demo_data(db):
    existing = db.execute("SELECT COUNT(*) AS total FROM users").fetchone()["total"]
    if existing > 0:
        return

    now = datetime.utcnow().isoformat(timespec="seconds")
    db.execute(
        """
        INSERT INTO users (username, email, password_hash, is_admin, created_at)
        VALUES (?, ?, ?, ?, ?)
        """,
        ("admin", "admin@local.test", generate_password_hash("admin123"), 1, now),
    )
    db.execute(
        """
        INSERT INTO users (username, email, password_hash, is_admin, created_at)
        VALUES (?, ?, ?, ?, ?)
        """,
        ("alice", "alice@local.test", generate_password_hash("user123"), 0, now),
    )

    servers = [
        ("srv-web-01", "192.168.1.10", "online", 42.0, 55.0, 61.0),
        ("srv-api-01", "192.168.1.11", "online", 67.0, 71.0, 43.0),
        ("srv-db-01", "192.168.1.12", "degraded", 84.0, 77.0, 80.0),
    ]
    for name, ip, status, cpu, ram, disk in servers:
        db.execute(
            """
            INSERT INTO servers (name, ip_address, status, cpu_usage, ram_usage, disk_usage, last_check)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (name, ip, status, cpu, ram, disk, now),
        )

    admin_id = db.execute(
        "SELECT id FROM users WHERE username = ?", ("admin",)
    ).fetchone()["id"]

    srv_db_id = db.execute(
        "SELECT id FROM servers WHERE name = ?", ("srv-db-01",)
    ).fetchone()["id"]

    alerts = [
        ("CPU critique", "cpu_usage", ">", 90, None),
        ("RAM critique", "ram_usage", ">", 85, None),
        ("Disque DB critique", "disk_usage", ">", 90, srv_db_id),
    ]
    for name, metric, comp, threshold, server_id in alerts:
        db.execute(
            """
            INSERT INTO alerts (name, metric, comparison, threshold, server_id, is_active, created_by, created_at)
            VALUES (?, ?, ?, ?, ?, 1, ?, ?)
            """,
            (name, metric, comp, threshold, server_id, admin_id, now),
        )

    for i in range(10):
        ts = (datetime.utcnow() - timedelta(minutes=10 - i)).isoformat(timespec="seconds")
        db.execute(
            """
            INSERT INTO platform_stats (active_users, total_requests, error_rate, avg_response_ms, collected_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                random.randint(18, 45),
                random.randint(800, 3000),
                round(random.uniform(0.1, 2.5), 2),
                round(random.uniform(90, 350), 2),
                ts,
            ),
        )

    db.execute(
        """
        INSERT INTO command_logs (user_id, command, target_server_id, status, output, executed_at)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (admin_id, "maintenance", 1, "success", "Maintenance terminee avec succes.", now),
    )
    db.commit()
