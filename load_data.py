"""
load_data.py - Week 10, updated for CW2: put the CSV files into the database.

The app fills an empty database by itself. Run this after fetch_data.py or fetch_storms.py to load the new files.
Careful: it replaces both data tables, so rows added on the Manage page are lost. Users are kept.

Run it:  python load_data.py
"""

from app_model.datasets import DATA_FOLDER, DATASETS
from app_model.db import connect_database
from app_model.records import RecordTable
from app_model.schema import create_user_table
from app_model.users import migrate_users_file

if __name__ == "__main__":
    conn = connect_database()
    create_user_table(conn)

    for dataset in DATASETS:
        if dataset.csv_path.exists():
            rows = RecordTable(conn, dataset.table).load_csv(dataset.csv_path)
            print(f"Loaded {rows} rows into the {dataset.table} table.")
        else:
            print(f"{dataset.csv_path.name} not found - run fetch_data.py first.")

    moved = migrate_users_file(conn, DATA_FOLDER / "users.txt")
    print(f"Moved {moved} user(s) from users.txt into the users table.")
    conn.close()
