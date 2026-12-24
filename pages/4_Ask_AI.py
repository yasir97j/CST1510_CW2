"""
pages/4_Ask_AI.py - Week 12: chat with an AI about your data.
"""

import os

import streamlit as st

from app_model.ai import AI_PROVIDER, ask_ai
from app_model.records import RecordTable
from app_model.schema import open_database
from app_model.session import choose_dataset, require_login

st.set_page_config(page_title="Ask AI", layout="wide")
require_login()
dataset = choose_dataset()


def find_api_key():
    """Look in an environment variable first, then in .streamlit/secrets.toml."""
    key = os.environ.get("AI_API_KEY")
    if key:
        return key
    try:
        return st.secrets["AI_API_KEY"]
    except Exception:          # no secrets file, or no such key
        return None


st.title(f"Ask AI about: {dataset.name}")
st.caption(f"Provider: {AI_PROVIDER}")

api_key = find_api_key()
if not api_key:
    st.info(
        "This page needs an API key.\n\n"
        "1. Get a free key at console.groq.com (or use an OpenAI key).\n"
        "2. Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml`.\n"
        "3. Paste your key in it, then restart the app."
    )
    st.stop()

conn = open_database()
df = RecordTable(conn, dataset.table).get_all()
conn.close()
if df.empty:
    st.info("This table is empty. Run `python load_data.py` in the terminal first.")
    st.stop()

# each data set has its own chat, so answers about storms do not mix with earthquakes
chat_name = f"chat_{dataset.table}"
if chat_name not in st.session_state:
    st.session_state[chat_name] = []

for message in st.session_state[chat_name]:
    with st.chat_message(message["role"]):
        st.write(message["content"])

question = st.chat_input("Ask a question about the data")
if question:
    with st.chat_message("user"):
        st.write(question)
    with st.spinner("Thinking..."):
        answer = ask_ai(question, df, api_key, st.session_state[chat_name])
    with st.chat_message("assistant"):
        st.write(answer)
    st.session_state[chat_name] += [
        {"role": "user", "content": question},
        {"role": "assistant", "content": answer},
    ]

if st.session_state[chat_name] and st.button("Clear chat"):
    st.session_state[chat_name] = []
    st.rerun()