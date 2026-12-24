"""
pages/3_Manage.py - Week 11, updated for CW2: add, edit and delete rows.
"""

import pandas as pd
import streamlit as st

from app_model.records import RecordTable
from app_model.schema import open_database
from app_model.session import choose_dataset, require_login

st.set_page_config(page_title="Manage", layout="wide")
require_login()
dataset = choose_dataset()

st.title(f"Manage: {dataset.name}")
conn = open_database()
records = RecordTable(conn, dataset.table)
if not records.exists():
    st.info("There is no data yet. Run `python fetch_data.py`, then `python load_data.py`.")
    st.stop()

df = records.get_all()
columns = records.get_columns()
is_number = {c: pd.api.types.is_numeric_dtype(df[c]) for c in columns}

add_tab, edit_tab, delete_tab = st.tabs(["Add a row", "Edit a value", "Delete a row"])

with add_tab:
    with st.form("add_form"):
        values = {}
        for column in columns:
            if is_number[column]:
                values[column] = st.number_input(column, value=0.0)
            else:
                values[column] = st.text_input(column)
        if st.form_submit_button("Add row"):
            problem = dataset.check_values(values)          # never trust what was typed
            if problem:
                st.error(problem)
            else:
                new_id = records.add(values)
                st.success(f"Row added. Its row_id is {new_id}.")

with edit_tab:
    row_id = st.number_input("row_id (shown on the Data page)", min_value=1, step=1, key="edit_id")
    column = st.selectbox("Column to change", columns, key="edit_col")
    if is_number[column]:
        new_value = st.number_input("New value", value=0.0, key="edit_number")
    else:
        new_value = st.text_input("New value", key="edit_text")
    if st.button("Save change"):
        problem = dataset.check_values({column: new_value})
        if problem:
            st.error(problem)
        elif records.update(int(row_id), column, new_value):
            st.success("Updated.")
        else:
            st.error("No row has that id.")
    st.caption("This row now:")
    st.dataframe(records.get_one(int(row_id)), hide_index=True)

with delete_tab:
    delete_id = st.number_input("row_id of the row to delete", min_value=1, step=1, key="delete_id")
    st.dataframe(records.get_one(int(delete_id)), hide_index=True)
    sure = st.checkbox("Yes, delete it for good")
    if st.button("Delete row", disabled=not sure):
        if records.delete(int(delete_id)):
            st.success("Deleted.")
        else:
            st.error("No row has that id.")

conn.close()
