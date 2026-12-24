"""
pages/1_Data.py - Week 11, updated for CW2: look at the data, search it and sort it.
"""

import streamlit as st

from app_model.records import RecordTable
from app_model.schema import open_database
from app_model.session import choose_dataset, require_login

st.set_page_config(page_title="Data", layout="wide")
require_login()
dataset = choose_dataset()

st.title(f"Data: {dataset.name}")
conn = open_database()
records = RecordTable(conn, dataset.table)

if not records.exists():
    st.info("There is no data yet. Run `python fetch_data.py` in the terminal first.")
    st.stop()

# search
left, right = st.columns([1, 2])
search_column = left.selectbox("Search in column", records.get_columns())
search_text = right.text_input("Contains")
if search_text:
    df = records.search(search_column, search_text)
else:
    df = records.get_all()

if df.empty:
    st.warning("No rows match your search.")
    st.stop()

# slider: keep only rows in the chosen range (it needs two different numbers to work)
low, high = float(df[dataset.measure].min()), float(df[dataset.measure].max())
if low < high:
    chosen = st.slider(f"{dataset.measure} range", low, high, (low, high))
    df = df[df[dataset.measure].between(*chosen)]

# sort
sort_column = st.selectbox("Sort by", df.columns)
largest_first = st.checkbox("Largest first", value=False)
df = df.sort_values(sort_column, ascending=not largest_first)

st.caption(f"Showing {len(df)} of {records.count()} rows")
st.dataframe(df, hide_index=True)
conn.close()
