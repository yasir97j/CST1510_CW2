"""
schema.py - Week 10, updated for CW2: create the tables and fill them.
"""

from app_model.datasets import DATASETS
from app_model.db import connect_database
from app_model.records import RecordTable


def create_user_table(conn):
    """Create the users table if it is not there yet."""
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            username      TEXT NOT NULL UNIQUE COLLATE NOCASE,
            password_hash TEXT NOT NULL,
            role          TEXT DEFAULT 'user'
        )
    """)
    conn.commit()


def fill_missing_tables(conn):
    """Load the CSV of every data set that has no table yet. Tables that exist are left alone."""
    for dataset in DATASETS:
        records = RecordTable(conn, dataset.table)
        if not records.exists() and dataset.csv_path.exists():
            records.load_csv(dataset.csv_path)


def open_database():
    """Connect, and make sure the tables are ready. Every page of the app starts with this."""
    conn = connect_database()
    create_user_table(conn)
    fill_missing_tables(conn)
    return conn
