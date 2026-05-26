import sqlite3
import json
import os
from typing import Dict, Any, Optional

DB_FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "digest.db")
if "AWS_LAMBDA_FUNCTION_NAME" in os.environ:
    DB_FILE = "/tmp/digest.db"

def get_connection() -> sqlite3.Connection:
    """Returns a connection to the SQLite database."""
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db() -> None:
    """Initializes the database schema if it doesn't already exist."""
    conn = get_connection()
    try:
        with conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS digests (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT NOT NULL,
                    date TEXT NOT NULL, -- Format: YYYY-MM-DD
                    activity_json TEXT NOT NULL,
                    email_sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE(username, date)
                )
            """)
    finally:
        conn.close()

def has_sent_today(username: str, date_str: str) -> bool:
    """
    Checks if an email digest has already been sent to this user for the specified date.
    
    Args:
        username: GitHub username.
        date_str: Date in 'YYYY-MM-DD' format.
    
    Returns:
        True if already sent, False otherwise.
    """
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT 1 FROM digests WHERE username = ? AND date = ?",
            (username.lower(), date_str)
        )
        return cursor.fetchone() is not None
    finally:
        conn.close()

def save_digest(username: str, date_str: str, activity_dict: Dict[str, Any]) -> None:
    """
    Saves a completed digest into the SQLite database.
    
    Args:
        username: GitHub username.
        date_str: Date in 'YYYY-MM-DD' format.
        activity_dict: Aggregated activity data to convert to JSON.
    """
    conn = get_connection()
    try:
        with conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO digests (username, date, activity_json, email_sent_at)
                VALUES (?, ?, ?, CURRENT_TIMESTAMP)
                """,
                (username.lower(), date_str, json.dumps(activity_dict))
            )
    finally:
        conn.close()
