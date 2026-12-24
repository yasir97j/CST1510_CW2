"""
main.py - Week 11, updated for CW2: the home page. Register and log in here.

Run it:  streamlit run main.py
"""

import streamlit as st

from app_model.datasets import DATASETS
from app_model.schema import open_database
from app_model.session import init_session, log_in, log_out
from app_model.users import get_user, login_user, register_user

st.set_page_config(page_title="Earthquake and Storm Data App", layout="wide")
init_session()

conn = open_database()

st.title("Earthquake and Storm Data App")
st.write("Explore, chart and edit real data about two kinds of natural disaster.")

# one picture and one sentence for each data set, side by side
for column, dataset in zip(st.columns(len(DATASETS)), DATASETS):
    if dataset.image_path.exists():
        column.image(str(dataset.image_path))
    column.subheader(dataset.name)
    column.write(dataset.about)

if st.session_state["logged_in"]:
    st.success(f"You are logged in as {st.session_state['username']}.")
    st.write("Use the menu on the left: **Data**, **Dashboard**, **Manage** and **Ask AI**.")
    if st.button("Log out"):
        log_out()
        st.rerun()
else:
    login_tab, register_tab = st.tabs(["Log in", "Register"])

    with login_tab:
        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Log in")
        if submitted:
            ok, message = login_user(conn, username, password)
            if ok:
                user = get_user(conn, username.strip())
                log_in(user[1], user[3])          # the username and role stored in the database
                st.rerun()
            else:
                st.error(message)

    with register_tab:
        with st.form("register_form"):
            new_name = st.text_input("Choose a username")
            new_password = st.text_input("Choose a password (8+ characters)", type="password")
            confirm = st.text_input("Confirm password", type="password")
            registered = st.form_submit_button("Register")
        if registered:
            if new_password != confirm:
                st.error("The two passwords do not match.")
            else:
                ok, message = register_user(conn, new_name, new_password)
                if ok:
                    st.success(message)
                else:
                    st.error(message)

conn.close()