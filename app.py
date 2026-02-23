"""
streamlit_app.py

Frontend UI that consumes FastAPI backend.
"""

import streamlit as st
from core.constants import CommonConstants
import requests

API_URL = "http://localhost:8000/query"

st.set_page_config(page_title="Enterprise Copilot", layout="wide")

st.title(f"🧠 {CommonConstants.APP_TITLE}")

# Initialize session memory
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

user_input = st.chat_input("Ask your business question...")

if user_input:
    st.session_state.chat_history.append(("user", user_input))

    try:
        response = requests.post(API_URL, json={"question": user_input})
        result = response.json()
    except Exception:
        result = {"error": "Backend not reachable"}

    st.session_state.chat_history.append(("assistant", result))

# Display chat
for role, message in st.session_state.chat_history:
    if role == "user":
        st.chat_message("user").write(message)
    else:
        st.chat_message("assistant").write(message)
