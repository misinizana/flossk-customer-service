# import streamlit as st
# import requests

# API_URL = "http://localhost:8000/chat"

# session = requests.Session()
# session.trust_env = False   # 🚨 THIS disables proxy usage


# st.title("💬 Simple Chatbot")

# # ✅ FIX: initialize FIRST
# if "chat" not in st.session_state:
#     st.session_state.chat = []

# # display chat
# for msg in st.session_state.chat:
#     st.write(msg)

# # input
# user_input = st.text_input("Ask something")

# if user_input:
#     st.session_state.chat.append(f"You: {user_input}")

#     res = session.post(API_URL, json={"message": user_input})
#     # answer = res.json()["response"]

#     try:
#         data = res.json()
#         answer = data.get("response") or data.get("answer") or "No response field returned"
#     except Exception:
#         answer = f"Backend error: {res.text}"

#     st.session_state.chat.append(f"Bot: {answer}")

#     st.rerun()

import streamlit as st
import requests

# -------------------------
# Backend URL
# -------------------------
API_URL = "http://127.0.0.1:8000/chat"

# -------------------------
# Page config
# -------------------------
st.set_page_config(page_title="Support Bot", page_icon="💬")

st.title("💬 Customer Support Chatbot")

# -------------------------
# Session state init
# -------------------------
if "chat" not in st.session_state:
    st.session_state.chat = []

# -------------------------
# Display chat history
# -------------------------
for msg in st.session_state.chat:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# -------------------------
# IMPORTANT: disable proxy issues
# -------------------------
session = requests.Session()
session.trust_env = False

# -------------------------
# Input box
# -------------------------
user_input = st.chat_input("Ask something...")

if user_input:

    # Save user message
    st.session_state.chat.append({
        "role": "user",
        "content": user_input
    })

    with st.chat_message("user"):
        st.markdown(user_input)

    # -------------------------
    # Call backend
    # -------------------------
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):

            try:
                res = session.post(
                    API_URL,
                    json={"message": user_input},
                    timeout=60
                )

                # Safe JSON parsing
                try:
                    data = res.json()
                    answer = data.get("response", "No response returned")
                except Exception:
                    answer = f"Backend returned invalid response: {res.text}"

                st.markdown(answer)

                # Save assistant response
                st.session_state.chat.append({
                    "role": "assistant",
                    "content": answer
                })

            except requests.exceptions.RequestException as e:
                error_msg = f"❌ Connection error: {str(e)}"
                st.error(error_msg)

                st.session_state.chat.append({
                    "role": "assistant",
                    "content": error_msg
                })