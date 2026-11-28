import html as _html

import streamlit as st

# Har card ko uske subject code ke hisaab se ek fixed accent colour milta hai
_PALETTE = [
    ("#5865F2", "#8b93ff"),  # blue
    ("#EB459E", "#ff8cc8"),  # pink
    ("#22c55e", "#7ee2a1"),  # green
    ("#f97316", "#fdba74"),  # orange
    ("#06b6d4", "#67e8f9"),  # cyan
    ("#a855f7", "#d8b4fe"),  # purple
]

_CARD_CSS = """
<style>
.sc-card {
    --a1: #5865F2;
    --a2: #8b93ff;
    position: relative;
    margin-bottom: 20px;
    padding: 26px 28px 24px 34px;
    border-radius: 28px;
    background: linear-gradient(160deg, #ffffff 0%, #f1f3ff 100%);
    border: 1px solid rgba(255, 255, 255, .95);
    box-shadow: 0 22px 40px rgba(40, 50, 140, .18), 0 6px 12px rgba(40, 50, 140, .10), inset 0 2px 0 rgba(255, 255, 255, .95), inset 0 -8px 18px rgba(88, 101, 242, .07);
    transform: perspective(900px) rotateX(0deg) rotateY(0deg) translateY(0);
    transform-style: preserve-3d;
    transition: transform .35s ease, box-shadow .35s ease;
    overflow: hidden;
    animation: scRise .6s ease both;
}
.sc-card::before {
    content: "";
    position: absolute;
    left: 0; top: 0; bottom: 0;
    width: 10px;
    background: linear-gradient(180deg, var(--a1), var(--a2));
    box-shadow: 4px 0 14px var(--a1);
}
.sc-card::after {
    content: "";
    position: absolute;
    top: -60%; left: -40%;
    width: 40%; height: 220%;
    background: linear-gradient(100deg, transparent, rgba(255, 255, 255, .65), transparent);
    transform: rotate(18deg) translateX(-200%);
    transition: transform .8s ease;
    pointer-events: none;
}
.sc-card:hover {
    transform: perspective(900px) rotateX(5deg) rotateY(-5deg) translateY(-10px);
    box-shadow: 0 40px 60px rgba(40, 50, 140, .28), 0 12px 20px rgba(40, 50, 140, .14), inset 0 2px 0 rgba(255, 255, 255, .95);
}
.sc-card:hover::after { transform: rotate(18deg) translateX(520%); }

.sc-head { display: flex; align-items: center; gap: 16px; }
.sc-badge {
    flex: 0 0 auto;
    width: 56px; height: 56px;
    display: flex; align-items: center; justify-content: center;
    border-radius: 18px;
    background: linear-gradient(145deg, var(--a2), var(--a1));
    color: #fff;
    font-size: 1.6rem;
    font-weight: 800;
    font-family: 'Outfit', sans-serif;
    text-shadow: 0 2px 4px rgba(0, 0, 0, .25);
    box-shadow: 0 8px 0 rgba(0, 0, 0, .12), 0 14px 22px rgba(0, 0, 0, .18), inset 0 2px 0 rgba(255, 255, 255, .5);
    transform: translateZ(40px);
}
.sc-title {
    margin: 0;
    color: #1e293b;
    font-size: 1.5rem;
    font-weight: 700;
    line-height: 1.15;
    font-family: 'Outfit', sans-serif;
    text-shadow: 0 2px 0 rgba(255, 255, 255, .9);
}
.sc-meta {
    margin: 14px 0 16px 0;
    color: #64748b;
    font-size: 1rem;
    font-family: 'Outfit', sans-serif;
}
.sc-code {
    display: inline-block;
    padding: 3px 12px;
    border-radius: 10px;
    color: #fff;
    font-weight: 600;
    background: linear-gradient(145deg, var(--a2), var(--a1));
    box-shadow: 0 4px 0 rgba(0, 0, 0, .12), 0 8px 14px rgba(0, 0, 0, .12);
}
.sc-section {
    display: inline-block;
    padding: 3px 12px;
    border-radius: 10px;
    color: #334155;
    font-weight: 600;
    background: #eef0ff;
    box-shadow: inset 0 2px 4px rgba(40, 50, 140, .10);
}
.sc-stats { display: flex; gap: 12px; flex-wrap: wrap; }
.sc-chip {
    padding: 8px 16px;
    border-radius: 16px;
    font-size: .95rem;
    font-family: 'Outfit', sans-serif;
    color: #1e293b;
    border: 1px solid rgba(255, 255, 255, .95);
    box-shadow: 0 6px 0 rgba(40, 50, 140, .08), 0 12px 18px rgba(40, 50, 140, .12), inset 0 2px 0 rgba(255, 255, 255, .95);
    transform: translateZ(25px);
    animation: scFloat 3.4s ease-in-out infinite;
}
.sc-chip b { font-size: 1.05rem; }

@keyframes scFloat {
    0%, 100% { transform: translateY(0); }
    50%      { transform: translateY(-5px); }
}
@keyframes scRise {
    from { opacity: 0; transform: perspective(900px) translateY(24px) rotateX(-8deg); }
    to   { opacity: 1; transform: perspective(900px) translateY(0) rotateX(0deg); }
}
@media (prefers-reduced-motion: reduce) {
    .sc-card, .sc-chip { animation: none !important; transition: none !important; }
}
</style>
"""


def subject_card(name, code, section, stats=None, footer_callback=None):
    safe_name = _html.escape(str(name))
    safe_code = _html.escape(str(code))
    safe_section = _html.escape(str(section))

    a1, a2 = _PALETTE[sum(ord(c) for c in str(code)) % len(_PALETTE)]
    initial = safe_name[:1].upper() if safe_name else "?"

    parts = [
        f'<div class="sc-card" style="--a1:{a1}; --a2:{a2};">',
        '<div class="sc-head">',
        f'<div class="sc-badge">{initial}</div>',
        f'<h3 class="sc-title">{safe_name}</h3>',
        '</div>',
        f'<p class="sc-meta">Code : <span class="sc-code">{safe_code}</span> &nbsp;|&nbsp; Section : <span class="sc-section">{safe_section}</span></p>',
    ]

    if stats:
        parts.append('<div class="sc-stats">')
        for i, (icon, label, value) in enumerate(stats):
            delay = f"{i * 0.35:.2f}s"
            parts.append(
                f'<div class="sc-chip" style="background: linear-gradient(160deg, #ffffff 0%, {a1}1f 100%); animation-delay:{delay};">'
                f'{icon} <b>{_html.escape(str(value))}</b> {_html.escape(str(label))}</div>'
            )
        parts.append('</div>')

    parts.append('</div>')

    # CSS aur HTML ko bina blank line ke ek hi block me bhejte hain,
    # taaki markdown beech me code-block na bana de
    css = " ".join(_CARD_CSS.split())
    st.markdown(css + "".join(parts), unsafe_allow_html=True)

    if footer_callback:
        footer_callback()