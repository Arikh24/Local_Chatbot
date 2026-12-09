import streamlit as st
import ollama
import time

MODEL = "qwen3:1.7b"
SYSTEM_PROMPT = "You are a helpful assistant. Answer briefly."
MAX_HISTORY = 9     # last 4 Q&A pairs + current question
MAX_CHARS = 4000    # longer messages may not fit in the 4096-token context window

st.title("Hello I am FRIDAY,"
         "              𝕨𝕙𝕒𝕥 𝕕𝕠 𝕪𝕠𝕦 𝕨𝕒𝕟𝕥 𝕥𝕠 𝕜𝕟𝕠𝕨?")

if "messages" not in st.session_state:
    st.session_state.messages = [{"role": "system", "content": SYSTEM_PROMPT}]

if "system_prompt" not in st.session_state:
    st.session_state.system_prompt = SYSTEM_PROMPT

with st.sidebar:
    if st.button("New chat"):
        st.session_state.messages = [{"role": "system", "content": SYSTEM_PROMPT}]
        st.session_state.system_prompt = SYSTEM_PROMPT
        st.rerun()

    if st.button("Clear chat"):
        st.session_state.messages = st.session_state.messages[:1]
        st.rerun()

    st.text_area("System prompt", key="system_prompt", height=150)

for msg in st.session_state.messages:
    if msg["role"] == "system":
        continue
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

user_input = st.chat_input("Type your message...")

if user_input is not None and not user_input.strip():
    st.warning("Please type a message.")
elif user_input is not None and len(user_input) > MAX_CHARS:
    st.warning(f"Message is too long ({len(user_input)} characters). Please keep it under {MAX_CHARS}.")
elif user_input:
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                system_msg = {"role": "system", "content": st.session_state.system_prompt}
                recent = st.session_state.messages[1:][-MAX_HISTORY:]
                messages_to_send = [system_msg] + recent

                start = time.time()  # start timer
                response = ollama.chat(model=MODEL, messages=messages_to_send, think=False)
                elapsed = time.time() - start  # total response time (seconds)
                tok_per_sec = response.eval_count / (response.eval_duration / 1_000_000_000)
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
            st.caption(f"⏱ {elapsed:.2f}s · {tok_per_sec:.1f} tok/s · {MODEL}")
            st.session_state.messages.append({"role": "assistant", "content": reply})
        else:
            st.session_state.messages.pop()  # remove failed user message