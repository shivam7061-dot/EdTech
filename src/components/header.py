import streamlit as st

LOGO_URL = "https://cdn-icons-png.flaticon.com/128/9371/9371255.png"

_FX_CSS = """
<style>
/* =====================================================
   BUTTON AURA: button ke bahar expanding glow rings
   ===================================================== */
button:not([role="tab"]):not(:disabled) { position: relative; }

button:not([role="tab"]):not(:disabled)::before,
button:not([role="tab"]):not(:disabled)::after {
    content: "";
    position: absolute;
    inset: 0;
    border-radius: 1.5rem;
    border: 2px solid var(--ring, var(--btn-top, #7480ff));
    opacity: 0;
    pointer-events: none;
    animation: btnRing 2.8s ease-out infinite;
}
button:not([role="tab"]):not(:disabled)::after { animation-delay: 1.4s; }
button[kind="tertiary"] { --ring: #8b93ff; }

@keyframes btnRing {
    0%   { inset: 0;      opacity: .75; border-radius: 1.5rem; }
    80%  { opacity: 0; }
    100% { inset: -14px;  opacity: 0;   border-radius: 2.4rem; }
}
/* hover par rings ruk jaate hain, button khud uthta hai */
button:not([role="tab"]):hover::before,
button:not([role="tab"]):hover::after { animation-play-state: paused; opacity: 0; }

/* In elements par 3D/aura nahi chahiye (dropdown arrow, Deploy, steppers) */
[data-baseweb="select"] button, [data-testid="stSelectbox"] button,
[data-testid="stToolbar"] button, [data-testid="stNumberInput"] button,
[data-testid="stDialog"] button[aria-label="Close"] {
    background: transparent !important;
    box-shadow: none !important;
    color: inherit !important;
    padding: 0 .5rem !important;
    transform: none !important;
    filter: none !important;
}
[data-baseweb="select"] button::before, [data-baseweb="select"] button::after,
[data-testid="stSelectbox"] button::before, [data-testid="stSelectbox"] button::after,
[data-testid="stToolbar"] button::before, [data-testid="stToolbar"] button::after,
[data-testid="stNumberInput"] button::before, [data-testid="stNumberInput"] button::after { display: none; }

/* Button text kam kategi: font aur padding thoda chhota */
div[data-testid="stButton"] button { padding: 10px 14px !important; }
div[data-testid="stButton"] button p {
    font-size: .95rem; white-space: nowrap; overflow: visible; text-overflow: clip;
}

/* =====================================================
   HEADER: floating logo, halo, orbiting dots, shimmer title
   ===================================================== */
.hd-wrap { display: flex; align-items: center; justify-content: center; gap: 14px; }
.hd-wrap.hd-home { flex-direction: column; margin: 30px 0; gap: 6px; }

.hd-logo {
    position: relative;
    display: flex; align-items: center; justify-content: center;
    animation: hdFloat 4s ease-in-out infinite;
}
.hd-logo img {
    position: relative; z-index: 2;
    filter: drop-shadow(0 14px 14px rgba(40, 50, 140, .35));
}
.hd-halo {
    position: absolute; z-index: 1;
    width: 130%; height: 130%;
    border-radius: 50%;
    background: radial-gradient(circle, rgba(88, 101, 242, .45) 0%, rgba(235, 69, 158, .22) 45%, transparent 70%);
    animation: hdPulse 3s ease-in-out infinite;
}
.hd-orbit {
    position: absolute; z-index: 3;
    width: 135%; height: 135%;
    border-radius: 50%;
    animation: hdSpin 7s linear infinite;
}
.hd-orbit i {
    position: absolute;
    width: 9px; height: 9px;
    border-radius: 50%;
    background: #fff;
    box-shadow: 0 0 10px 3px rgba(255, 255, 255, .9), 0 0 18px 6px rgba(88, 101, 242, .6);
}
.hd-orbit i:nth-child(1) { top: -4px; left: 50%; }
.hd-orbit i:nth-child(2) { bottom: 12%; left: 6%;  background: #ff8cc8; box-shadow: 0 0 10px 3px #ff8cc8; }
.hd-orbit i:nth-child(3) { bottom: 12%; right: 6%; background: #67e8f9; box-shadow: 0 0 10px 3px #67e8f9; }

.hd-title {
    margin: 0 !important;
    text-shadow: none !important;
    background: linear-gradient(90deg, #5865F2, #EB459E, #38bdf8, #5865F2);
    background-size: 300% 100%;
    -webkit-background-clip: text; background-clip: text;
    -webkit-text-fill-color: transparent; color: transparent;
    filter: drop-shadow(0 4px 0 rgba(88, 101, 242, .25));
    animation: hdShine 5s linear infinite;
}
.hd-title.hd-title-home {
    background: linear-gradient(90deg, #E0E3FF, #ffffff, #ffc2e3, #E0E3FF);
    background-size: 300% 100%;
    -webkit-background-clip: text; background-clip: text;
}

@keyframes hdFloat {
    0%, 100% { transform: translateY(0) rotate(-2deg); }
    50%      { transform: translateY(-9px) rotate(2deg); }
}
@keyframes hdPulse {
    0%, 100% { transform: scale(.9);  opacity: .7; }
    50%      { transform: scale(1.12); opacity: 1; }
}
@keyframes hdSpin { to { transform: rotate(360deg); } }
@keyframes hdShine { to { background-position: 300% 0; } }

@media (prefers-reduced-motion: reduce) {
    button::before, button::after, .hd-logo, .hd-halo, .hd-orbit, .hd-title { animation: none !important; }
}
</style>
"""


def _inject_fx():
    # CSS ko ek line me bhejte hain taaki markdown beech me code-block na bana de
    st.markdown(" ".join(_FX_CSS.split()), unsafe_allow_html=True)


def style_base_layout():
    st.markdown(
        """
        <style>
        .block-container {padding-top: 1.5rem; max-width: 1200px;}
        div[data-testid="stMetric"] {background: #f4f6fb; padding: 12px 16px; border-radius: 10px;}
        div[data-testid="stMetric"] * {color: #1f3a68 !important;}
        </style>
        """,
        unsafe_allow_html=True,
    )


def _logo_html(height):
    return (
        '<div class="hd-logo">'
        '<span class="hd-halo"></span>'
        '<span class="hd-orbit"><i></i><i></i><i></i></span>'
        f"<img src='{LOGO_URL}' style='height:{height}px;' />"
        "</div>"
    )


def header_home():
    _inject_fx()
    st.markdown(
        '<div class="hd-wrap hd-home">'
        + _logo_html(100)
        + "<h1 class='hd-title hd-title-home' style='text-align:center'>EdTech</h1>"
        + "</div>",
        unsafe_allow_html=True,
    )


def header_dashboard(title=None, username=None):
    _inject_fx()
    st.markdown(
        '<div class="hd-wrap">'
        + _logo_html(85)
        + "<h2 class='hd-title' style='text-align:left'>EdTech</h2>"
        + "</div>",
        unsafe_allow_html=True,
    )
    if title:
        st.subheader(title)
    if username:
        st.caption(f"Logged in as {username}")