import sqlite3
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

DB_PATH = ROOT / "helpdesk.db"


def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():
    with get_connection() as connection:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL,
                department TEXT,
                original_message TEXT,
                sanitized_message TEXT,
                category TEXT,
                priority TEXT,
                outcome TEXT,
                kb_id TEXT,
                ticket_id TEXT,
                reason TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS audit_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                conversation_id INTEGER,
                reviewer TEXT,
                previous_outcome TEXT,
                new_outcome TEXT,
                reason TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS tickets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ticket_id TEXT UNIQUE,
                idempotency_key TEXT UNIQUE,
                username TEXT,
                category TEXT,
                priority TEXT,
                summary TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)


def save_conversation(data: dict) -> int:
    with get_connection() as connection:

        cursor = connection.execute("""
            INSERT INTO conversations (
                username,
                department,
                original_message,
                sanitized_message,
                category,
                priority,
                outcome,
                kb_id,
                ticket_id,
                reason
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            data["username"],
            data["department"],
            data["original_message"],
            data["sanitized_message"],
            data["category"],
            data["priority"],
            data["outcome"],
            data.get("kb_id"),
            data.get("ticket_id"),
            data["reason"]
        ))

        return cursor.lastrowid


def get_all_conversations():
    with get_connection() as connection:
        return connection.execute("""
            SELECT * FROM conversations
            ORDER BY id DESC
        """).fetchall()


def save_audit_override(
    conversation_id: int,
    reviewer: str,
    previous_outcome: str,
    new_outcome: str,
    reason: str
):
    with get_connection() as connection:
        connection.execute("""
            INSERT INTO audit_logs (
                conversation_id,
                reviewer,
                previous_outcome,
                new_outcome,
                reason
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            conversation_id,
            reviewer,
            previous_outcome,
            new_outcome,
            reason
        ))


def get_audit_logs():
    with get_connection() as connection:
        return connection.execute("""
            SELECT * FROM audit_logs
            ORDER BY id DESC
        """).fetchall()