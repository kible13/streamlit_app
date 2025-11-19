import streamlit as st
from openai import OpenAI

st.title("실습 2: Chat 페이지")

if "api_key" not in st.session_state or not st.session_state.api_key:
    st.error("메인 페이지에서 먼저 OpenAI API Key를 입력하세요.")
    st.stop()

client = OpenAI(api_key=st.session_state.api_key)

if "chat_messages" not in st.session_state:
    st.session_state.chat_messages = []

if st.button("Clear"):
    st.session_state.chat_messages = []
    st.success("대화를 초기화했습니다.")

st.write("---")

for msg in st.session_state.chat_messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

prompt = st.chat_input("메시지를 입력하세요")

if prompt:
    with st.chat_message("user"):
        st.markdown(prompt)
    st.session_state.chat_messages.append({"role": "user", "content": prompt})

    with st.chat_message("assistant"):
        try:
            history_lines = []
            for m in st.session_state.chat_messages:
                prefix = "User" if m["role"] == "user" else "Assistant"
                history_lines.append(f"{prefix}: {m['content']}")
            history_text = "\n".join(history_lines)

            response = client.responses.create(
                model="gpt-5-mini",
                input=history_text + "\nAssistant:"
            )

            try:
                answer = response.output_text
            except Exception:
                answer = str(response)

            st.markdown(answer)
            st.session_state.chat_messages.append(
                {"role": "assistant", "content": answer}
            )
        except Exception as e:
            st.error(f"OpenAI API 호출 중 오류가 발생했습니다:\n\n{e}")