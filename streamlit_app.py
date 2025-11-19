import streamlit as st
st.write("Hello World")
import streamlit as st
from openai import OpenAI

st.set_page_config(page_title="실습 1: gpt-5-mini Q&A")

st.title("실습 1: gpt-5-mini 모델로 Q&A")

if "api_key" not in st.session_state:
    st.session_state.api_key = ""

st.session_state.api_key = st.text_input(
    "OpenAI API Key를 입력하세요",
    type="password",
    value=st.session_state.api_key
)

question = st.text_input("질문을 입력하세요")

@st.cache_data
def ask_gpt(question, api_key):
    client = OpenAI(api_key=api_key)
    resp = client.responses.create(
        model="gpt-5-mini",
        input=question
    )

    out = getattr(resp, "output", None)

    if isinstance(out, list) and out:
        for item in out:
            content = getattr(item, "content", None)
            if isinstance(content, list):
                for c in content:
                    text = getattr(c, "text", None)
                    if text:
                        return text

    if hasattr(resp, "output_text"):
        return resp.output_text

    return "응답에서 텍스트를 찾지 못했습니다."

if st.button("질문하기"):
    if not st.session_state.api_key:
        st.error("먼저 OpenAI API Key를 입력하세요.")
    elif not question.strip():
        st.error("질문을 입력하세요.")
    else:
        with st.spinner("생각 중..."):
            answer = ask_gpt(question, st.session_state.api_key)
        st.subheader("gpt-5-mini의 답변")
        st.write(answer)
