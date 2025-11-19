import streamlit as st
from openai import OpenAI

def show_message(msg):
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# 1) API Key 확인
if "api_key" not in st.session_state or not st.session_state.api_key:
    st.error("메인 페이지에서 먼저 OpenAI API Key를 입력하세요.")
    st.stop()

# 2) OpenAI 클라이언트 생성
client = OpenAI(api_key=st.session_state.api_key)

# 3) PDF 업로드 → 벡터 스토어 생성
pdf_file = st.file_uploader("PDF 파일을 업로드하세요", type=["pdf"], accept_multiple_files=False)
if pdf_file is not None:
    vector_store = client.vector_stores.create(name="ChatPDF")
    file_batch = client.vector_stores.file_batches.upload_and_poll(
        vector_store_id=vector_store.id,
        files=[pdf_file],          # Streamlit UploadedFile 그대로 사용
    )
    st.session_state.vector_store = vector_store

# 벡터 스토어 없으면 종료
if "vector_store" not in st.session_state:
    st.markdown("먼저 PDF 파일을 업로드하세요.")
    st.stop()

# 4) 채팅 히스토리 초기화
if "chatpdf_messages" not in st.session_state:
    st.session_state.chatpdf_messages = []

# 페이지 제목
st.header("실습 4: ChatPDF")

# 버튼들
col1, col2 = st.columns(2)
with col1:
    if st.button("대화만 초기화 (Clear)"):
        st.session_state.chatpdf_messages = []

with col2:
    if st.button("PDF 삭제 (벡터 스토어 삭제)"):
        st.session_state.chatpdf_messages = []
        client.vector_stores.delete(st.session_state.vector_store.id)
        del st.session_state.vector_store
        st.experimental_rerun()

# 이전 대화 출력
for msg in st.session_state.chatpdf_messages:
    show_message(msg)

# 5) 사용자 질문 → Responses + File Search
if prompt := st.chat_input("PDF 내용에 대해 질문해 보세요"):
    user_msg = {"role": "user", "content": prompt}
    show_message(user_msg)
    st.session_state.chatpdf_messages.append(user_msg)

    response = client.responses.create(
        model="gpt-5-mini",
        input=st.session_state.chatpdf_messages,
        tools=[
            {
                "type": "file_search",
                "vector_store_ids": [st.session_state.vector_store.id],
            }
        ],
    )

    assistant_msg = {
        "role": "assistant",
        "content": response.output_text,
    }
    show_message(assistant_msg)
    st.session_state.chatpdf_messages.append(assistant_msg)