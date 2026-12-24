"""
records.py - Week 10, updated for CW2: one class that can work with any data table.

In Week 10 these were loose functions that only knew one table.
Now RecordTable remembers its connection and its table name (self.conn and self.table),
so the same code works for earthquakes and for storms.

Each row can be found by its row_id (SQLite's built-in rowid).
"""

import pandas as pd


class RecordTable:
    """One table in the database, with methods to create, read, update and delete its rows."""

    def __init__(self, conn, table):
        self.conn = conn
        self.table = table          # always one of our own names from datasets.py, never typed by a user

    # ---- set up -------------------------------------------------------------

    def exists(self):
        """True if this table is already in the database."""
        cur = self.conn.cursor()
        cur.execute("SELECT name FROM sqlite_master WHERE type = 'table' AND name = ?", (self.table,))
        return cur.fetchone() is not None

    def load_csv(self, csv_path):
        """Copy a CSV file into the table (replacing what was there). Returns the number of rows."""
        df = pd.read_csv(csv_path)
        df.to_sql(self.table, self.conn, if_exists="replace", index=False)
        return len(df)

    # ---- read ---------------------------------------------------------------

    def get_columns(self):
        """The column names of the table."""
        cur = self.conn.cursor()
        cur.execute(f"SELECT * FROM {self.table} LIMIT 0")
        return [column[0] for column in cur.description]

    def get_all(self):
        """Every row, with a row_id column at the front."""
        return pd.read_sql(f"SELECT rowid AS row_id, * FROM {self.table}", self.conn)

    def get_one(self, row_id):
        """One row (an empty table if the row_id does not exist)."""
        sql = f"SELECT rowid AS row_id, * FROM {self.table} WHERE rowid = ?"
        return pd.read_sql(sql, self.conn, params=(row_id,))

    def count(self):
        """How many rows there are."""
        cur = self.conn.cursor()
        cur.execute(f"SELECT COUNT(*) FROM {self.table}")
        return cur.fetchone()[0]

    def search(self, column, text):
        """Rows where a column contains some text."""
        self._check_column(column)
        sql = f"SELECT rowid AS row_id, * FROM {self.table} WHERE {column} LIKE ?"
        return pd.read_sql(sql, self.conn, params=(f"%{text}%",))

    # ---- create, update, delete -----------------------------------------------

    def add(self, values):
        """INSERT one row. 'values' is a dictionary {column: value}. Returns the new row_id."""
        for column in values:
            self._check_column(column)
        names = ", ".join(values)
        marks = ", ".join("?" for _ in values)
        cur = self.conn.cursor()
        cur.execute(f"INSERT INTO {self.table} ({names}) VALUES ({marks})", tuple(values.values()))
        self.conn.commit()
        return cur.lastrowid

    def update(self, row_id, column, value):
        """UPDATE one value in one row. Returns how many rows changed (0 if the row_id does not exist)."""
        self._check_column(column)
        cur = self.conn.cursor()
        cur.execute(f"UPDATE {self.table} SET {column} = ? WHERE rowid = ?", (value, row_id))
        self.conn.commit()
        return cur.rowcount

    def delete(self, row_id):
        """DELETE one row. Returns how many rows were deleted."""
        cur = self.conn.cursor()
        cur.execute(f"DELETE FROM {self.table} WHERE rowid = ?", (row_id,))
        self.conn.commit()
        return cur.rowcount

    # ---- safety -----------------------------------------------------------------

    def _check_column(self, column):
        """A ? can protect a value but not a column NAME, so names are checked against the real list."""
        if column not in self.get_columns():
            raise ValueError(f"Unknown column: {column}")
