"""
tests/test_project.py - Week 12 (optional): automatic checks that need no internet and no API key.

Run them from the CST1510_CW2 folder:  python -m pytest
"""

import pandas as pd
import pytest

from app_model.ai import ask_ai, build_data_summary
from app_model.db import connect_database
from app_model.records import RecordTable
from app_model.schema import create_user_table
from app_model.users import get_user, login_user, register_user


def make_db(tmp_path):
    """A fresh, empty database in a temporary folder for each test."""
    conn = connect_database(tmp_path / "test.db")
    create_user_table(conn)
    return conn


def make_records(tmp_path):
    """A small table with two rows, so each test knows exactly what is in it."""
    conn = make_db(tmp_path)
    pd.DataFrame({"name": ["a", "b"], "score": [1.0, 2.0]}).to_sql("records", conn, index=False)
    return RecordTable(conn, "records")


# ---- users ---------------------------------------------------------------------

def test_register_then_login(tmp_path):
    conn = make_db(tmp_path)
    assert register_user(conn, "anna", "longenough1")[0] is True
    assert login_user(conn, "anna", "longenough1")[0] is True


def test_wrong_password_is_refused(tmp_path):
    conn = make_db(tmp_path)
    register_user(conn, "anna", "longenough1")
    assert login_user(conn, "anna", "not-the-password")[0] is False


def test_duplicate_username_is_refused(tmp_path):
    conn = make_db(tmp_path)
    register_user(conn, "anna", "longenough1")
    assert register_user(conn, "ANNA", "longenough1")[0] is False


def test_password_is_not_stored_as_plain_text(tmp_path):
    conn = make_db(tmp_path)
    register_user(conn, "anna", "longenough1")
    assert "longenough1" not in get_user(conn, "anna")[2]


def test_very_long_password_does_not_crash(tmp_path):
    """bcrypt raises an error above 72 bytes, so we must stop it first."""
    conn = make_db(tmp_path)
    assert register_user(conn, "anna", "x" * 73)[0] is False
    assert register_user(conn, "anna", "x" * 72)[0] is True
    assert login_user(conn, "anna", "x" * 73)[0] is False


def test_sql_injection_does_not_log_in(tmp_path):
    """The ? placeholder treats this as a strange username, not as SQL."""
    conn = make_db(tmp_path)
    register_user(conn, "anna", "longenough1")
    assert login_user(conn, "' OR '1'='1", "longenough1")[0] is False


# ---- data ----------------------------------------------------------------------

def test_add_update_delete(tmp_path):
    records = make_records(tmp_path)
    new_id = records.add({"name": "c", "score": 3.0})
    assert records.count() == 3
    records.update(new_id, "score", 9.0)
    assert records.get_one(new_id).iloc[0]["score"] == 9.0
    records.delete(new_id)
    assert records.count() == 2


def test_update_changes_only_one_row(tmp_path):
    """If the WHERE was missing, both rows would change and this would fail."""
    records = make_records(tmp_path)
    assert records.update(1, "score", 9.0) == 1
    assert list(records.get_all()["score"]) == [9.0, 2.0]


def test_changing_a_row_that_does_not_exist(tmp_path):
    records = make_records(tmp_path)
    assert records.update(999, "score", 9.0) == 0
    assert records.delete(999) == 0


def test_search_finds_a_known_row(tmp_path):
    records = make_records(tmp_path)
    assert len(records.search("name", "a")) == 1


def test_unknown_column_is_blocked(tmp_path):
    records = make_records(tmp_path)
    with pytest.raises(ValueError):
        records.search("score; DROP TABLE records", "x")


# ---- AI (no network: a fake client stands in) -----------------------------------

class FakeClient:
    """Pretends to be the AI client and remembers what it was sent."""

    def __init__(self):
        self.sent = None
        self.chat = self
        self.completions = self

    def create(self, **kwargs):
        self.sent = kwargs["messages"]
        message = type("Message", (), {"content": "fake answer"})()
        choice = type("Choice", (), {"message": message})()
        return type("Response", (), {"choices": [choice]})()


def test_summary_mentions_rows_and_columns():
    text = build_data_summary(pd.DataFrame({"x": [1, 2, 3]}))
    assert "3 rows" in text and "x" in text


def test_summary_counts_the_categories():
    text = build_data_summary(pd.DataFrame({"kind": ["cat", "cat", "dog"]}))
    assert "cat: 2" in text and "dog: 1" in text


def test_ask_ai_sends_the_question_and_returns_the_answer():
    client = FakeClient()
    answer = ask_ai("How many rows?", pd.DataFrame({"x": [1, 2]}), client=client)
    assert answer == "fake answer"
    assert client.sent[-1] == {"role": "user", "content": "How many rows?"}


def test_ask_ai_without_a_key_does_not_crash():
    assert "No API key" in ask_ai("hi", pd.DataFrame({"x": [1]}))