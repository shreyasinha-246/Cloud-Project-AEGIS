import sqlite3
from pathlib import Path
from datetime import datetime

DB_PATH = Path(__file__).with_name("aegis.db")

def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with connect() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS metrics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                cpu REAL, ram REAL, disk REAL,
                network_sent REAL, network_received REAL,
                network_sent_total REAL, network_received_total REAL
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS alerts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                category TEXT NOT NULL,
                value REAL,
                threshold REAL,
                message TEXT NOT NULL
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value INTEGER NOT NULL
            )
        """)
        defaults = {
            "cpu_threshold": 80,
            "ram_threshold": 85,
            "disk_threshold": 90
        }
        for key, value in defaults.items():
            conn.execute("INSERT OR IGNORE INTO settings(key, value) VALUES (?, ?)", (key, value))

def save_reading(data):
    with connect() as conn:
        conn.execute("""
            INSERT INTO metrics
            (timestamp, cpu, ram, disk, network_sent, network_received,
             network_sent_total, network_received_total)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            datetime.now().astimezone().isoformat(timespec="seconds"),
            data["cpu"], data["ram"], data["disk"],
            data["network_sent"], data["network_received"],
            data["network_sent_total"], data["network_received_total"]
        ))

def save_alert(category, value, threshold, message):
    with connect() as conn:
        conn.execute("""
            INSERT INTO alerts(timestamp, category, value, threshold, message)
            VALUES (?, ?, ?, ?, ?)
        """, (
            datetime.now().astimezone().isoformat(timespec="seconds"),
            category, value, threshold, message
        ))

def get_recent_readings(limit=40):
    with connect() as conn:
        rows = conn.execute(
            "SELECT * FROM metrics ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
    return [dict(row) for row in reversed(rows)]

def get_recent_alerts(limit=30):
    with connect() as conn:
        rows = conn.execute(
            "SELECT * FROM alerts ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
    return [dict(row) for row in rows]

def get_settings():
    with connect() as conn:
        rows = conn.execute("SELECT key, value FROM settings").fetchall()
    return {row["key"]: row["value"] for row in rows}

def update_settings(values):
    with connect() as conn:
        for key, value in values.items():
            conn.execute("UPDATE settings SET value = ? WHERE key = ?", (value, key))
