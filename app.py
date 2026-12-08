import streamlit as st
import ollama

MODEL = "qwen3:1.7b"
SYSTEM_PROMPT = "You are a helpful assistant. Answer briefly."
MAX_HISTORY = 9 

st.title("Hello I am FRIDAY,"
         "              𝕨𝕙𝕒𝕥 𝕕𝕠 𝕪𝕠𝕦 𝕨𝕒𝕟𝕥 𝕥𝕠 𝕜𝕟𝕠𝕨?")

if "messages" not in st.session_state:
    st.session_state.messages = [{"role": "system", "content": SYSTEM_PROMPT}]

with st.sidebar:
    if st.button("New chat"):
        st.session_state.messages = [{"role": "system", "content": SYSTEM_PROMPT}]
        st.rerun()

    if st.button("Clear chat"):
        st.session_state.messages = st.session_state.messages[:1]
        st.rerun()

for msg in st.session_state.messages:
    if msg["role"] == "system":
        continue
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

user_input = st.chat_input("Type your message...")
if user_input:
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                system_msg = st.session_state.messages[0]
                recent = st.session_state.messages[1:][-MAX_HISTORY:]
                messages_to_send = [system_msg] + recent

                response = ollama.chat(model=MODEL, messages=messages_to_send, think=False)
                reply = response["message"]["content"]
            except ConnectionError:
                reply = None
                st.error("Cannot connect to Ollama. Please make sure Ollama is running.")
            except ollama.ResponseError as e:
                reply = None
                st.error(f"Model error: {e.error}")
            except Exception as e:
                reply = None
                st.error(f"Unexpected error: {e}")

        if reply:
            st.markdown(reply)
            st.session_state.messages.append({"role": "assistant", "content": reply})
        else:
            st.session_state.messages.pop()