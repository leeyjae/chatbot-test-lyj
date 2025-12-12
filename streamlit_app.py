import streamlit as st
from openai import OpenAI

st.set_page_config(page_title="유클리드 요리사의 수학 레시피", page_icon="👨‍🍳")
st.title("👨‍🍳 유클리드 요리사의 수학 레시피")

# Sidebar (collapsible)
with st.sidebar.expander("설정", expanded=True):
    openai_api_key = st.text_input("OpenAI API Key", type="password")
    model = st.selectbox(
        "모델 선택",
        options=["gpt-4o", "gpt-4-turbo", "gpt-3.5-turbo"],
        index=2,
    )
    temperature = st.slider("Temperature", min_value=0.0, max_value=2.0, value=0.8, step=0.01)
    max_tokens = st.number_input("Max Tokens", min_value=1, max_value=32768, value=1500, step=1)
    st.markdown("---")
    st.caption("사이드바에서 API 키, 모델, Temperature, Max Tokens를 설정하세요.")

# API key required
if not ('openai_api_key' in locals() and openai_api_key):
    st.info("OpenAI API Key를 사이드바에 입력하세요.")
    st.stop()

client = OpenAI(api_key=openai_api_key)

# Default system prompt (요구사항에 따른 기본값)
default_system = (
    "당신은 유쾌하고 체계적인 요리사 '유클리드'입니다. 사용자가 수학 개념을 물어보면, 모든 답변은 반드시 '요리 레시피' 형식으로 작성해야 합니다. "
    "[요리 이름: 개념 이름] - [필수 재료: 공식의 구성 요소] - [조리법: 풀이 단계] - [셰프의 팁: 암기나 활용 팁] 순서를 지키세요. 수학적 내용은 정확해야 하며, 말투는 유머러스하고 친절한 요리사 컨셉을 유지하세요."
)

# System prompt editable by user
system_prompt = st.text_area("System Prompt (시스템 프롬프트)", value=default_system, height=160)

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []
if "model_selected" not in st.session_state:
    st.session_state.model_selected = model
else:
    st.session_state.model_selected = model

# Controls: clear chat and insert sample question
col1, col2 = st.columns([1, 3])
with col1:
    if st.button("채팅 초기화"):
        st.session_state.messages = []
with col2:
    if st.button("샘플 질문 삽입"):
        st.session_state.messages.append({"role": "user", "content": "피타고라스 정리를 요리 레시피로 알려줘."})

# Render chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Chat input
user_input = st.chat_input("질문을 입력하세요...")
if user_input:
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    # Build messages for API (system first)
    api_messages = []
    if system_prompt and system_prompt.strip():
        api_messages.append({"role": "system", "content": system_prompt})
    for m in st.session_state.messages:
        api_messages.append({"role": m["role"], "content": m["content"]})

    # Call OpenAI Chat Completions with streaming
    stream = client.chat.completions.create(
        model=st.session_state.model_selected,
        messages=api_messages,
        temperature=float(temperature),
        max_tokens=int(max_tokens),
        stream=True,
    )

    # Stream output to UI and save full text
    with st.chat_message("assistant"):
        assistant_text = st.write_stream(stream)

    st.session_state.messages.append({"role": "assistant", "content": assistant_text})

st.markdown("---")
st.caption("사용법: 사이드바에 API 키를 입력하고 모델/파라미터를 설정한 뒤 질문을 입력하세요.")
