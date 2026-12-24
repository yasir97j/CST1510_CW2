"""
pages/2_Dashboard.py - Week 11, updated for CW2: numbers and charts about the data.

My questions:
    Earthquakes: which magnitude type (mag_type) has the highest average magnitude?
    Storms:      which category of storm has the highest average wind, and which month?
"""

import streamlit as st

from app_model.records import RecordTable
from app_model.schema import open_database
from app_model.session import choose_dataset, require_login

st.set_page_config(page_title="Dashboard", layout="wide")
require_login()
dataset = choose_dataset()

st.title(f"Dashboard: {dataset.name}")
conn = open_database()
records = RecordTable(conn, dataset.table)
if not records.exists() or records.count() == 0:
    st.info("There is no data yet. Run `python fetch_data.py`, then `python load_data.py`.")
    st.stop()
df = records.get_all()
conn.close()

# choose what to look at: only text columns with a few different values make a readable chart
text_columns = [c for c in df.select_dtypes(exclude="number").columns if df[c].nunique() <= 20]
number_columns = [c for c in df.select_dtypes("number").columns if c != "row_id"]

category = st.sidebar.selectbox("Group by", text_columns, index=text_columns.index(dataset.group_by))
value = st.sidebar.selectbox("Measure", number_columns, index=number_columns.index(dataset.measure))

# filter
choices = sorted(df[category].dropna().unique())
chosen = st.sidebar.multiselect(f"Show these {category} values", choices, default=choices)
df = df[df[category].isin(chosen)].dropna(subset=[value])

if df.empty:
    st.warning("No rows match these filters.")
    st.stop()

# headline numbers
c1, c2, c3 = st.columns(3)
c1.metric("Rows", len(df))
c2.metric(f"Average {value}", round(df[value].mean(), 2))
c3.metric(f"Highest {value}", df[value].max())

# charts
left, right = st.columns(2)
left.subheader(f"Rows per {category}")
left.bar_chart(df[category].value_counts())
right.subheader(f"Average {value} per {category}")
right.bar_chart(df.groupby(category)[value].mean())

# answer to my question
st.subheader(f"Which {category} has the highest average {value}?")
averages = df.groupby(category)[value].mean().sort_values(ascending=False)
st.success(f"Highest: {averages.index[0]} (average {value}: {round(averages.iloc[0], 2)})")
st.dataframe(averages.round(2).rename(f"average {value}"))
