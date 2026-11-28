import streamlit as st
from src.components.header import header_home
from src.components.footer import footer_home
from src.ui.style_base_layout import style_base_layout, style_background_home

_CHIPS = ["🙂 Face ID Login", "🎙️ Voice Attendance", "📊 Live Graphs", "⚠️ Early Warnings", "📝 Marks & Results"]

_CSS = """
<style>
/* ---------- tagline + feature chips ---------- */
.hs-tag {
    text-align: center; margin: -6px 0 14px 0;
    color: #fff; font-family: 'Outfit', sans-serif;
    font-size: 1.15rem; font-weight: 500; letter-spacing: .3px;
    text-shadow: 0 3px 10px rgba(20, 20, 90, .35);
}
.hs-chips { display: flex; flex-wrap: wrap; gap: 10px; justify-content: center; margin: 0 0 30px 0; }
.hs-chip {
    padding: 7px 16px; border-radius: 999px;
    color: #fff; font-family: 'Outfit', sans-serif; font-size: .9rem; font-weight: 600;
    background: rgba(255, 255, 255, .16);
    border: 1px solid rgba(255, 255, 255, .45);
    backdrop-filter: blur(8px);
    box-shadow: 0 8px 16px rgba(20, 20, 90, .22), inset 0 1px 0 rgba(255, 255, 255, .5);
    animation: hsChip 3.4s ease-in-out infinite;
}
@keyframes hsChip { 0%, 100% { transform: translateY(0); } 50% { transform: translateY(-6px); } }

/* ---------- role cards ---------- */
div[data-testid="stHorizontalBlock"] { perspective: 1400px; }

.stApp div[data-testid="stColumn"] {
    position: relative;
    overflow: hidden;
    text-align: center;
    transform-style: preserve-3d;
    animation: hsRise .8s cubic-bezier(.2, .8, .2, 1) both;
}
.stApp div[data-testid="stColumn"]:nth-child(2) { animation-delay: .15s; }

/* hover par 3D tilt (card apni taraf se jhukta hai) */
.stApp div[data-testid="stColumn"]:nth-child(1):hover {
    transform: translateY(-12px) rotateX(4deg) rotateY(7deg);
}
.stApp div[data-testid="stColumn"]:nth-child(2):hover {
    transform: translateY(-12px) rotateX(4deg) rotateY(-7deg);
}

/* shine sweep */
.stApp div[data-testid="stColumn"]::after {
    content: ""; position: absolute; top: -20%; bottom: -20%; left: -60%; width: 35%;
    background: linear-gradient(100deg, transparent, rgba(255, 255, 255, .75), transparent);
    transform: rotate(14deg) translateX(-250%);
    transition: transform .9s ease;
    pointer-events: none;
}
.stApp div[data-testid="stColumn"]:hover::after { transform: rotate(14deg) translateX(900%); }

@keyframes hsRise {
    from { opacity: 0; transform: translateY(50px) rotateX(-12deg) scale(.96); }
    to   { opacity: 1; transform: translateY(0) rotateX(0) scale(1); }
}

/* ---------- mascot: floating + glow ---------- */
.stApp div[data-testid="stColumn"] [data-testid="stImage"] {
    display: flex; justify-content: center; margin: 14px 0 18px 0;
}
.stApp div[data-testid="stColumn"] [data-testid="stImage"] img {
    animation: hsFloat 3.6s ease-in-out infinite;
    filter: drop-shadow(0 18px 14px rgba(40, 50, 140, .35));
}
.stApp div[data-testid="stColumn"]:nth-child(2) [data-testid="stImage"] img { animation-delay: 1.2s; }
.stApp div[data-testid="stColumn"]:hover [data-testid="stImage"] img {
    animation: hsWave 1.1s ease-in-out infinite;
}
@keyframes hsFloat {
    0%, 100% { transform: translateY(0) rotate(-2deg); }
    50%      { transform: translateY(-14px) rotate(2deg); }
}
@keyframes hsWave {
    0%, 100% { transform: translateY(-8px) rotate(-6deg) scale(1.08); }
    50%      { transform: translateY(-8px) rotate(6deg) scale(1.08); }
}

/* ---------- portal buttons: poori width ---------- */
.stApp div[data-testid="stColumn"] div[data-testid="stButton"] button {
    width: 100%;
    padding: 14px 20px !important;
}
.stApp div[data-testid="stColumn"] div[data-testid="stButton"] button p {
    font-size: 1.05rem; font-weight: 700;
}

@media (prefers-reduced-motion: reduce) {
    .hs-chip, .stApp div[data-testid="stColumn"], .stApp div[data-testid="stColumn"] [data-testid="stImage"] img {
        animation: none !important;
    }
}
</style>
"""


def _extras():
    chips = "".join(
        f'<span class="hs-chip" style="animation-delay:{i * 0.3:.1f}s">{c}</span>'
        for i, c in enumerate(_CHIPS)
    )
    st.markdown(
        " ".join(_CSS.split())
        + '<p class="hs-tag">Smart attendance, marks and insights, powered by AI</p>'
        + f'<div class="hs-chips">{chips}</div>',
        unsafe_allow_html=True,
    )


def home_screen():

    header_home()
    style_background_home()
    style_base_layout()
    _extras()

    col1, col2 = st.columns(2, gap="large")

    with col1:
        st.header("I'm Student")
        st.image("https://i.ibb.co/844D9Lrt/mascot-student.png", width=120)
        if st.button('Student Portal', type='primary', icon=':material/arrow_outward:', icon_position='right'):
            st.session_state['login_type'] = 'student'
            st.rerun()

    with col2:
        st.header("I'm Teacher")
        st.image("https://i.ibb.co/CsmQQV6X/mascot-prof.png", width=145)
        if st.button('Teacher Portal', type='primary', icon=':material/arrow_outward:', icon_position='right'):
            st.session_state['login_type'] = 'teacher'
            st.rerun()

    footer_home()