"""
session.py - Week 11, updated for CW2: remember who is logged in and which data set is chosen.
(st.session_state survives page reruns.)
"""

import streamlit as st

from app_model.datasets import DATASETS, get_dataset


def init_session():
    """Make sure the values we need exist."""
    if "logged_in" not in st.session_state:
        st.session_state["logged_in"] = False
        st.session_state["username"] = ""
        st.session_state["role"] = ""
    # Streamlit forgets a widget's value when you change page. Saving it again here keeps it.
    st.session_state["dataset"] = st.session_state.get("dataset", DATASETS[0].name)


def log_in(username, role):
    st.session_state["logged_in"] = True
    st.session_state["username"] = username
    st.session_state["role"] = role


def log_out():
    """Forget everything about this user, including their AI chats."""
    st.session_state.clear()
    init_session()


def require_login():
    """Put this at the top of every page that needs a login. Logged out? The page stops here."""
    init_session()
    if not st.session_state["logged_in"]:
        st.warning("Please log in first: go to the Home page.")
        st.stop()
    st.sidebar.write(f"Logged in as **{st.session_state['username']}**")


def choose_dataset():
    """Show the data set buttons in the sidebar. Returns the Dataset object the user picked."""
    names = [dataset.name for dataset in DATASETS]
    choice = st.sidebar.radio("Data set", names, key="dataset")
    return get_dataset(choice)
