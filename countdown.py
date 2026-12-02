"""
페이지 1: 잠실 롯데월드타워 새해 카운트다운 (ASCII 불꽃놀이)
- 같은 폴더의 newyear.html 을 읽어서 Streamlit 화면 안에 그대로 띄워요.
"""
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="잠실 새해 카운트다운", page_icon="🎆", layout="wide")

# Streamlit 기본 여백을 줄여서 불꽃놀이 화면을 크게 보여주기
st.markdown(
    """
    <style>
      .block-container { padding-top: 1.2rem; padding-bottom: 0; max-width: 100%; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.caption("화면을 한 번 클릭한 뒤 **Space** 카운트다운 · **↑↓** 눈 세기 · **←→** 바람 · 클릭하면 그 자리에서 불꽃")

# newyear.html 파일 내용을 읽어서 iframe 으로 표시
html = (Path(__file__).parent / "newyear.html").read_text(encoding="utf-8")
components.html(html, height=780, scrolling=False)
