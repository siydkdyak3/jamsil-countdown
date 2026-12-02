import streamlit as st
from groq import Groq

# 1. 페이지 기본 설정
st.set_page_config(page_title="Groq AI 디자인 챗봇", page_icon="💬", layout="centered")

st.title("💬 Groq AI 크리에이티브 챗봇")
st.caption("🚀 Powered by Groq LPU System | 디자인 & 파이썬 코딩 멘토")

# 배포 서버의 Secrets 에 GROQ_API_KEY 가 있으면 그걸 쓰고, 없으면 사이드바에서 직접 입력받아요.
# (API 키는 절대 코드에 직접 쓰지 않기!)
try:
    secret_key = st.secrets.get("GROQ_API_KEY", "")
except Exception:
    secret_key = ""

# 2. 사이드바 설정 (API Key 및 모델/페르소나 변경)
with st.sidebar:
    st.header("🔑 기본 설정")
    if secret_key:
        st.success("서버에 저장된 API Key 사용 중")
        groq_api_key = secret_key
    else:
        groq_api_key = st.text_input("Groq API Key를 입력하세요", type="password")

    model_options = [
        "openai/gpt-oss-20b",
        "qwen/qwen3.8-27b",
    ]
    selected_model = st.selectbox("사용할 AI 모델 선택", model_options, index=0)

    st.markdown("---")
    st.header("🎭 AI 페르소나 설정")
    system_prompt = st.text_area(
        "AI의 역할을 정의해 보세요:",
        value=(
            "너는 홍익대학교 디자인 전공 학생들을 돕는 친절하고 창의적인 'AI 디자인 & 파이썬 멘토'야. "
            "시각 디자인, 컬러 팔레트, 타이포그래피, UI/UX 아이디어뿐만 아니라 "
            "디자인을 구현하기 위한 파이썬 코드도 알기 쉽게 설명해 줘."
        ),
        height=150,
    )

    st.markdown("---")
    if st.button("🗑️ 대화 내용 초기화", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

# 3. 대화 기록(Session State) 초기화
if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": "안녕하세요! 디자인 아이디어 브레인스토밍부터 파이썬 코드 작성까지 무엇이든 물어보세요. 어떤 작업을 도와드릴까요? 🎨",
        }
    ]

# 4. 화면에 기존 대화 기록 출력
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# 5. 사용자 채팅 입력 및 AI 응답 처리
if prompt := st.chat_input("메시지를 입력하세요... (예: 바우하우스 스타일의 컬러 팔레트 추천해 줘)"):
    if not groq_api_key:
        st.warning("⚠️ 먼저 왼쪽 사이드바에 Groq API Key를 입력해 주세요!")
        st.stop()

    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner(f"{selected_model} 모델이 생각하는 중..."):
            try:
                client = Groq(api_key=groq_api_key)
                api_messages = [{"role": "system", "content": system_prompt}]
                for m in st.session_state.messages:
                    api_messages.append({"role": m["role"], "content": m["content"]})

                completion = client.chat.completions.create(
                    model=selected_model,
                    messages=api_messages,
                    temperature=0.7,
                    max_tokens=2048,
                )
                clean_response = completion.choices[0].message.content.strip()
                st.markdown(clean_response)
                st.session_state.messages.append({"role": "assistant", "content": clean_response})
            except Exception as e:
                st.error(f"에러가 발생했습니다: {e}")
