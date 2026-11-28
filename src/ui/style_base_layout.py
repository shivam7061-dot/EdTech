import streamlit as st


# ---------------------------------------------------
# Shared: animated glow orbs + 3D perspective floor
# ---------------------------------------------------
def _scene_css(c1, c2, c3, grid_rgb):
    css = """
    .stApp::before {
        content: "";
        position: fixed;
        inset: -10%;
        z-index: 0;
        pointer-events: none;
        background:
            radial-gradient(circle at 12% 18%, __C1__ 0, transparent 38%),
            radial-gradient(circle at 88% 12%, __C2__ 0, transparent 36%),
            radial-gradient(circle at 72% 88%, __C3__ 0, transparent 40%);
        animation: orbDrift 18s ease-in-out infinite alternate;
    }
    .stApp::after {
        content: "";
        position: fixed;
        left: -50%;
        right: -50%;
        bottom: -12vh;
        height: 55vh;
        z-index: 0;
        pointer-events: none;
        background-image:
            linear-gradient(rgba(__GRID__, .35) 1px, transparent 1px),
            linear-gradient(90deg, rgba(__GRID__, .35) 1px, transparent 1px);
        background-size: 70px 70px;
        transform: perspective(520px) rotateX(62deg);
        transform-origin: center bottom;
        -webkit-mask-image: linear-gradient(to top, rgba(0,0,0,.9), transparent 85%);
        mask-image: linear-gradient(to top, rgba(0,0,0,.9), transparent 85%);
        animation: gridMove 6s linear infinite;
    }
    [data-testid="stAppViewContainer"] { position: relative; z-index: 1; }

    @keyframes orbDrift {
        0%   { transform: translate3d(0, 0, 0) scale(1); }
        100% { transform: translate3d(-3%, 2.5%, 0) scale(1.1); }
    }
    @keyframes gridMove {
        0%   { background-position: 0 0, 0 0; }
        100% { background-position: 0 70px, 0 0; }
    }
    @keyframes bgShift {
        0%   { background-position: 0% 50%; }
        50%  { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }
    """
    return (
        css.replace("__C1__", c1)
        .replace("__C2__", c2)
        .replace("__C3__", c3)
        .replace("__GRID__", grid_rgb)
    )


# ---------------------------------------------------
# Home screen background (blurple 3D scene)
# ---------------------------------------------------
def style_background_home():
    scene = _scene_css(
        "rgba(235, 69, 158, .45)",
        "rgba(255, 255, 255, .28)",
        "rgba(56, 189, 248, .40)",
        "255, 255, 255",
    )
    st.markdown("""
        <style>
        .stApp {
            background: linear-gradient(135deg, #4650d8 0%, #5865F2 40%, #7b5cf2 70%, #4650d8 100%) !important;
            background-size: 220% 220% !important;
            animation: bgShift 16s ease infinite;
        }

        .stApp div[data-testid="stColumn"] {
            background: linear-gradient(160deg, #F2F3FF 0%, #E0E3FF 100%) !important;
            padding: 2.5rem !important;
            border-radius: 5rem !important;
            box-shadow:
                0 40px 70px rgba(15, 15, 80, .35),
                0 12px 24px rgba(15, 15, 80, .20),
                inset 0 3px 0 rgba(255, 255, 255, .85),
                inset 0 -10px 24px rgba(88, 101, 242, .14);
            transition: transform .35s ease, box-shadow .35s ease;
        }
        .stApp div[data-testid="stColumn"]:hover {
            transform: translateY(-8px);
            box-shadow:
                0 55px 85px rgba(15, 15, 80, .42),
                0 16px 30px rgba(15, 15, 80, .22),
                inset 0 3px 0 rgba(255, 255, 255, .9),
                inset 0 -10px 24px rgba(88, 101, 242, .18);
        }
        </style>
    """ + "<style>" + scene + "</style>", unsafe_allow_html=True)


# ---------------------------------------------------
# Dashboard background (light 3D scene)
# ---------------------------------------------------
def style_background_dashboard():
    scene = _scene_css(
        "rgba(88, 101, 242, .30)",
        "rgba(235, 69, 158, .22)",
        "rgba(56, 189, 248, .26)",
        "88, 101, 242",
    )
    st.markdown("""
        <style>
        .stApp {
            background: linear-gradient(135deg, #E0E3FF 0%, #EEF0FF 45%, #FDE8F4 100%) !important;
            background-size: 200% 200% !important;
            animation: bgShift 20s ease infinite;
        }
        </style>
    """ + "<style>" + scene + "</style>", unsafe_allow_html=True)


# ---------------------------------------------------
# Base layout: fonts, buttons, tabs, inputs, tables, etc.
# ---------------------------------------------------
def style_base_layout():
    st.markdown("""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Climate+Crisis:YEAR@1979&display=swap');
        @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@100..900&display=swap');

        :root {
            --primary: #5865F2;
            --primary-dark: #3a43b0;
            --pink: #EB459E;
            --ink: #1f2340;
            --glass: rgba(255, 255, 255, .72);
            --glass-border: rgba(255, 255, 255, .9);
            --shadow-soft: 0 10px 24px rgba(40, 50, 140, .12);
            --shadow-deep: 0 22px 44px rgba(40, 50, 140, .20), 0 6px 12px rgba(40, 50, 140, .10);
        }

        #MainMenu, footer { visibility: hidden; }
        header[data-testid="stHeader"] { background: transparent; }

        .block-container {
            padding-top: 1.5rem !important;
            animation: riseIn .6s ease;
        }
        @keyframes riseIn {
            from { opacity: 0; transform: translateY(16px); }
            to   { opacity: 1; transform: none; }
        }

        /* ---------- Headings (3D layered text) ---------- */
        h1 {
            font-family: 'Climate Crisis', sans-serif !important;
            font-size: 3.5rem !important;
            line-height: 1.1 !important;
            margin-bottom: 0rem !important;
            text-shadow: 2px 2px 0 rgba(88, 101, 242, .30), 5px 5px 0 rgba(235, 69, 158, .18);
        }
        h2 {
            font-family: 'Climate Crisis', sans-serif !important;
            font-size: 2rem !important;
            line-height: 0.9 !important;
            margin-bottom: 0rem !important;
            text-shadow: 2px 2px 0 rgba(88, 101, 242, .28), 4px 4px 0 rgba(235, 69, 158, .16);
        }
        h3, h4, p, label, span { font-family: 'Outfit', sans-serif; }

        hr {
            border: none !important;
            height: 3px !important;
            border-radius: 3px;
            background: linear-gradient(90deg, transparent, rgba(88, 101, 242, .45), rgba(235, 69, 158, .35), transparent) !important;
        }

        /* ---------- 3D buttons ---------- */
        button:not([role="tab"]) {
            --btn-top: #7480ff;
            --btn-bot: #4c57e0;
            --btn-edge: #3a43b0;
            --btn-glow: rgba(88, 101, 242, .42);

            border-radius: 1.5rem !important;
            background: linear-gradient(180deg, var(--btn-top), var(--btn-bot)) !important;
            color: white !important;
            padding: 10px 20px !important;
            border: none !important;
            box-shadow:
                0 6px 0 var(--btn-edge),
                0 14px 22px var(--btn-glow),
                inset 0 2px 0 rgba(255, 255, 255, .35) !important;
            transition: transform .15s ease, box-shadow .15s ease, filter .15s ease !important;
        }
        button[kind="secondary"] {
            --btn-top: #ff6db8;
            --btn-bot: #e03c93;
            --btn-edge: #b0296f;
            --btn-glow: rgba(235, 69, 158, .42);
        }
        button[kind="tertiary"] {
            --btn-top: #333745;
            --btn-bot: #07080c;
            --btn-edge: #000000;
            --btn-glow: rgba(0, 0, 0, .35);
        }
        button:not([role="tab"]):hover {
            transform: translateY(-3px);
            filter: brightness(1.07);
        }
        button:not([role="tab"]):active {
            transform: translateY(4px);
            box-shadow:
                0 2px 0 var(--btn-edge),
                0 5px 9px var(--btn-glow),
                inset 0 2px 0 rgba(255, 255, 255, .25) !important;
        }
        button:not([role="tab"]):disabled {
            opacity: .5;
            transform: none;
            filter: grayscale(.4);
            box-shadow: 0 3px 0 var(--btn-edge) !important;
        }

        /* Buttons jinko 3D style nahi chahiye (stepper, dialog close) */
        [data-testid="stNumberInput"] button,
        div[role="dialog"] button[aria-label="Close"] {
            background: transparent !important;
            box-shadow: none !important;
            color: inherit !important;
            padding: 0 .5rem !important;
            transform: none !important;
            filter: none !important;
        }

        /* ---------- Tabs (3D pills) ---------- */
        div[data-baseweb="tab-list"] {
            gap: .5rem;
            background: rgba(255, 255, 255, .55);
            border: 1px solid var(--glass-border);
            border-radius: 1.6rem;
            padding: .4rem;
            box-shadow: inset 0 2px 6px rgba(40, 50, 140, .10), var(--shadow-soft);
        }
        div[data-baseweb="tab-highlight"], div[data-baseweb="tab-border"] { display: none !important; }

        button[role="tab"] {
            border-radius: 1.2rem !important;
            padding: .55rem 1.2rem !important;
            border: none !important;
            background: transparent !important;
            color: #4b5563 !important;
            font-weight: 600;
            transition: all .2s ease !important;
        }
        button[role="tab"] p { color: inherit !important; font-weight: 600; }
        button[role="tab"]:hover { background: rgba(88, 101, 242, .10) !important; }
        button[role="tab"][aria-selected="true"] {
            background: linear-gradient(180deg, #7480ff, #4c57e0) !important;
            color: white !important;
            box-shadow: 0 5px 0 #3a43b0, 0 10px 18px rgba(88, 101, 242, .35), inset 0 2px 0 rgba(255, 255, 255, .35) !important;
            transform: translateY(-2px);
        }
        button[role="tab"][aria-selected="true"] p { color: white !important; }

        /* ---------- Metrics (floating 3D cards) ---------- */
        [data-testid="stMetric"] {
            background: linear-gradient(160deg, #ffffff 0%, #f1f3ff 100%);
            border: 1px solid var(--glass-border);
            border-radius: 1.4rem;
            padding: 1rem 1.3rem;
            box-shadow: var(--shadow-deep), inset 0 2px 0 rgba(255, 255, 255, .9);
            transition: transform .25s ease, box-shadow .25s ease;
        }
        [data-testid="stMetric"]:hover {
            transform: translateY(-5px) rotateX(3deg);
            box-shadow: 0 30px 50px rgba(40, 50, 140, .25), 0 8px 16px rgba(40, 50, 140, .12);
        }

        /* ---------- Alerts / toasts ---------- */
        [data-testid="stAlert"] {
            border-radius: 1.3rem !important;
            border: none !important;
            box-shadow: 0 10px 20px rgba(0, 0, 0, .08), inset 0 2px 0 rgba(255, 255, 255, .5);
        }
        [data-testid="stToast"] {
            border-radius: 1.2rem !important;
            box-shadow: var(--shadow-deep) !important;
        }

        /* ---------- Inputs ---------- */
        div[data-baseweb="input"], div[data-baseweb="textarea"], div[data-baseweb="select"] > div {
            border-radius: 1rem !important;
            background: rgba(255, 255, 255, .88) !important;
            border: 1px solid rgba(88, 101, 242, .18) !important;
            box-shadow: inset 0 3px 6px rgba(40, 50, 140, .07), 0 6px 14px rgba(88, 101, 242, .08) !important;
            transition: box-shadow .2s ease, border-color .2s ease;
        }
        div[data-baseweb="input"]:focus-within, div[data-baseweb="textarea"]:focus-within {
            border-color: var(--primary) !important;
            box-shadow: 0 0 0 4px rgba(88, 101, 242, .18), 0 8px 18px rgba(88, 101, 242, .18) !important;
        }
        div[data-baseweb="base-input"] { background: transparent !important; }

        /* ---------- Tables / charts ---------- */
        [data-testid="stDataFrame"], [data-testid="stTable"] {
            border-radius: 1.3rem;
            overflow: hidden;
            box-shadow: var(--shadow-deep);
            border: 1px solid var(--glass-border);
        }
        [data-testid="stVegaLiteChart"], [data-testid="stArrowVegaLiteChart"] {
            background: rgba(255, 255, 255, .6);
            border-radius: 1.4rem;
            padding: .8rem;
            box-shadow: var(--shadow-soft);
            border: 1px solid var(--glass-border);
        }

        /* ---------- Expander ---------- */
        [data-testid="stExpander"] {
            background: var(--glass);
            border: 1px solid var(--glass-border) !important;
            border-radius: 1.3rem !important;
            box-shadow: var(--shadow-soft);
            backdrop-filter: blur(8px);
        }
        [data-testid="stExpander"] details { border: none !important; background: transparent !important; }

        /* ---------- Dialog (popup) ---------- */
        div[data-testid="stDialog"] { backdrop-filter: blur(6px); }
        div[data-testid="stDialog"] div[role="dialog"] {
            border-radius: 2rem !important;
            background: linear-gradient(160deg, #ffffff 0%, #eef0ff 100%) !important;
            box-shadow: 0 40px 80px rgba(20, 20, 80, .35), inset 0 2px 0 rgba(255, 255, 255, .9) !important;
        }

        /* ---------- Camera ---------- */
        [data-testid="stCameraInput"] {
            border-radius: 1.6rem;
            overflow: hidden;
            box-shadow: var(--shadow-deep);
        }

        /* ---------- Scrollbar ---------- */
        ::-webkit-scrollbar { width: 10px; height: 10px; }
        ::-webkit-scrollbar-track { background: transparent; }
        ::-webkit-scrollbar-thumb {
            background: linear-gradient(180deg, #7480ff, #EB459E);
            border-radius: 10px;
        }

        /* ---------- Reduced motion ---------- */
        @media (prefers-reduced-motion: reduce) {
            .stApp, .stApp::before, .stApp::after, .block-container { animation: none !important; }
            button:not([role="tab"]), [data-testid="stMetric"] { transition: none !important; }
        }
        </style>
    """, unsafe_allow_html=True)