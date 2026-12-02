"""
페이지: 🤖 AI와 함께 쏘는 새해 불꽃
1) 사용자가 새해 소원/하고 싶은 말을 입력하면
2) Groq AI 가 따뜻한 답장 + 그 마음에 어울리는 불꽃 설계도(JSON)를 만들어 주고
3) 그 설계도(색·모양·세기·하늘 문구)대로 롯데월드타워 위에 불꽃이 터져요.
"""
import json
import re
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components
from groq import Groq

st.set_page_config(page_title="AI 새해 불꽃", page_icon="🎆", layout="wide")
st.markdown(
    "<style>.block-container{padding-top:1.2rem;padding-bottom:0;max-width:100%;}</style>",
    unsafe_allow_html=True,
)

# ── API 키: 서버 Secrets 에 있으면 사용, 없으면 사이드바에서 입력
try:
    secret_key = st.secrets.get("GROQ_API_KEY", "")
except Exception:
    secret_key = ""
with st.sidebar:
    st.header("🔑 설정")
    if secret_key:
        st.success("서버에 저장된 API Key 사용 중")
        api_key = secret_key
    else:
        api_key = st.text_input("Groq API Key", type="password", help="없으면 체험 모드(AI 없이 간단 규칙)로 동작해요")
    model = st.selectbox("AI 모델", ["openai/gpt-oss-20b", "qwen/qwen3.8-27b"], index=0)
    if st.button("🗑️ 대화 초기화", use_container_width=True):
        st.session_state.pop("chat", None)
        st.session_state.pop("show", None)
        st.rerun()

# ── AI 에게 주는 역할: 답장 + 불꽃 설계도를 JSON 으로만 답하게
SYSTEM = """너는 잠실 롯데월드타워 새해 불꽃놀이의 'AI 불꽃 연출가'야.
사용자가 새해 소원이나 하고 싶은 말을 보내면, 그 마음을 읽고 아래 JSON 형식으로만 답해. JSON 밖에 다른 글은 쓰지 마.
{
  "reply": "사용자에게 건네는 따뜻하고 재치 있는 한국어 답장 (2~3문장, 반말 금지)",
  "mood": "기쁨 | 설렘 | 위로 | 응원 | 사랑 | 차분 | 열정 중 하나",
  "colors": ["#RRGGBB", "#RRGGBB", "#RRGGBB"],
  "shape": "peony | ring | heart | willow | crown | cascade 중 하나",
  "intensity": 1에서 5 사이 정수,
  "message": "밤하늘에 띄울 아주 짧은 문구 (한글 12자 이내)"
}
규칙:
- colors 는 마음에 어울리는 채도 높은 네온 색 2~4개 (밤하늘에서 잘 보이게, 너무 어두운 색 금지)
- 사랑·고백·가족 → heart, 위로·그리움 → willow(천천히 늘어지는 금빛), 응원·도전 → crown 또는 cascade, 축하·기쁨 → peony 또는 ring
- 들뜨고 신날수록 intensity 를 높게, 조용하고 차분할수록 낮게
"""

# ── API 키가 없을 때 쓰는 체험 모드 (키워드로 간단히 고르기)
def demo_plan(text: str) -> dict:
    rules = [
        (["사랑", "좋아", "고백", "가족", "엄마", "아빠", "연인"], "heart", ["#ff2bd6", "#ff2a4d", "#ffd0e8"], "사랑해요", 3, "사랑이 가득한 새해가 되길 바라요. 마음이 꼭 닿을 거예요!"),
        (["힘들", "지쳤", "우울", "그리워", "보고싶"], "willow", ["#ffd98a", "#ffb020"], "괜찮아요", 2, "올해 정말 애쓰셨어요. 새해엔 조금 더 편안한 날들이 이어지길 바라요."),
        (["합격", "취업", "졸업", "도전", "성공", "시험"], "cascade", ["#19ff8c", "#2fb8ff", "#fff27a"], "할 수 있다!", 5, "그 목표, 새해에 꼭 이루실 거예요. 불꽃처럼 힘차게 응원할게요!"),
    ]
    for keys, shape, colors, msg, lv, reply in rules:
        if any(k in text for k in keys):
            return {"reply": reply, "mood": "", "colors": colors, "shape": shape, "intensity": lv, "message": msg}
    return {"reply": "멋진 새해 인사 고마워요! 2027년이 반짝반짝 빛나길 바라며 불꽃을 쏘아 올릴게요.",
            "mood": "기쁨", "colors": ["#ff2a4d", "#19ff8c", "#a64bff", "#2fb8ff"], "shape": "peony",
            "intensity": 4, "message": "HAPPY 2027"}


def ask_ai(history: list, text: str) -> dict:
    client = Groq(api_key=api_key)
    msgs = [{"role": "system", "content": SYSTEM}]
    for m in history[-6:]:                       # 최근 대화만 같이 보내서 맥락 유지
        msgs.append({"role": m["role"], "content": m["content"]})
    msgs.append({"role": "user", "content": text})
    try:   # JSON 모드 지원 모델이면 JSON 만 받기
        res = client.chat.completions.create(model=model, messages=msgs, temperature=0.8,
                                             max_tokens=800, response_format={"type": "json_object"})
    except Exception:
        res = client.chat.completions.create(model=model, messages=msgs, temperature=0.8, max_tokens=800)
    raw = res.choices[0].message.content or ""
    m = re.search(r"\{.*\}", raw, re.S)          # 혹시 앞뒤에 글이 붙어도 JSON 부분만 꺼내기
    plan = json.loads(m.group(0) if m else raw)
    return plan


# ── 화면 구성: 왼쪽 대화, 오른쪽 불꽃
st.title("🎆 AI와 함께 쏘는 새해 불꽃")
st.caption("새해 소원이나 하고 싶은 말을 보내 보세요. AI가 답장하고, 그 마음에 어울리는 불꽃을 직접 설계해 쏘아 올려요.")

if "chat" not in st.session_state:
    st.session_state.chat = [{"role": "assistant",
                              "content": "안녕하세요! 저는 잠실의 AI 불꽃 연출가예요 🎇 새해에 이루고 싶은 소원이나 누군가에게 전하고 싶은 말을 들려주세요."}]

left, right = st.columns([1, 2], gap="medium")

with left:
    box = st.container(height=560)
    with box:
        for m in st.session_state.chat:
            with st.chat_message(m["role"]):
                st.markdown(m["content"])
    prompt = st.chat_input("예) 내년엔 꼭 취업하고 싶어 / 엄마한테 사랑한다고 전해줘")

if prompt:
    st.session_state.chat.append({"role": "user", "content": prompt})
    try:
        if api_key:
            with st.spinner("AI가 불꽃을 설계하는 중..."):
                plan = ask_ai(st.session_state.chat[:-1], prompt)
        else:
            plan = demo_plan(prompt)
            plan["reply"] += "  \n_(체험 모드: 사이드바에 Groq API Key를 넣으면 진짜 AI가 답해요)_"
    except Exception as e:
        plan = demo_plan(prompt)
        plan["reply"] = f"앗, AI 연결에 문제가 있었어요({e}). 대신 제가 골라서 쏘아 올릴게요! " + plan["reply"]

    shape_ko = {"peony": "국화", "ring": "고리", "heart": "하트", "willow": "버드나무",
                "crown": "타워 꼭대기 분수", "cascade": "타워 연쇄 폭발"}.get(plan.get("shape"), plan.get("shape"))
    chips = " ".join(f"`{c}`" for c in plan.get("colors", []))
    detail = f"\n\n🎨 **불꽃 설계** — 모양: {shape_ko} · 세기: {'🔥' * int(plan.get('intensity', 3))} · 색: {chips}"
    st.session_state.chat.append({"role": "assistant", "content": plan.get("reply", "") + detail})
    st.session_state.show = plan
    st.rerun()

with right:
    html = (Path(__file__).parent / "newyear.html").read_text(encoding="utf-8")
    show = st.session_state.get("show")
    if show:
        # AI 설계도를 HTML 안에 넣어서, 화면이 뜨자마자 그 불꽃이 발사되게
        safe = json.dumps(show, ensure_ascii=False).replace("</", "<\\/")
        html = html.replace("/*AI_SHOW*/", f"window.AI_SHOW = {safe};")
    components.html(html, height=640, scrolling=False)
    if show and st.button("🔁 이 불꽃 다시 보기"):
        st.rerun()
