"""
앱 입구: 왼쪽 메뉴에 보일 페이지들을 정해요.
Streamlit Cloud 에서 배포할 때 'Main file path' 는 이 파일(streamlit_app.py)이에요.
"""
import streamlit as st

pages = [
    st.Page("ai_fireworks.py", title="AI 새해 불꽃", icon="🤖", default=True),
    st.Page("countdown.py", title="새해 카운트다운", icon="🎆"),
    st.Page("chatbot.py", title="챗봇", icon="💬"),
]
st.navigation(pages).run()
