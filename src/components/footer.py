import json

import streamlit as st
import streamlit.components.v1 as components

# Animation kitni faded ho (0.1 = bahut halki, 0.6 = tez dikhe)
FADE_LIGHT = 0.34   # dashboard
FADE_DARK = 0.40    # home

# (top %, left %, emoji, size px, idle animation)
_SPOTS = [
    (7, 4, "🎓", 46, "bob"), (11, 22, "📚", 40, "sway"), (6, 45, "💡", 42, "pulse"),
    (9, 68, "✏️", 40, "sway"), (7, 90, "🧠", 46, "flip"), (25, 10, "⭐", 38, "spin"),
    (29, 33, "🔬", 36, "bob"), (23, 58, "📐", 38, "sway"), (27, 82, "🏆", 44, "pulse"),
    (45, 3, "📝", 40, "sway"), (47, 24, "🚀", 42, "orbit"), (43, 50, "🌟", 36, "spin"),
    (46, 74, "🎯", 40, "flip"), (48, 94, "📖", 40, "bob"), (65, 8, "🧪", 40, "sway"),
    (69, 30, "💻", 42, "pulse"), (63, 55, "🎒", 40, "bob"), (67, 78, "🔭", 40, "orbit"),
    (85, 5, "🏅", 42, "flip"), (89, 26, "✨", 36, "spin"), (86, 48, "🎓", 40, "bob"),
    (91, 70, "📚", 40, "sway"), (87, 92, "💡", 44, "pulse"),
]

# JavaScript: ye code Streamlit page me inject hota hai aur wahin chalta hai
_JS = """
<script>
function main(cfg) {
  var W0 = window, D0 = document;

  // Agar ye same theme ki animation pehle se chal rahi hai, to dobara shuru nahi karte
  var existing = D0.getElementById('amb-canvas');
  if (existing && existing.isConnected && W0.__ambSig === cfg.sig) { return; }
  if (W0.__ambStop) { try { W0.__ambStop(); } catch (e) {} }
  if (existing) { existing.remove(); }
  W0.__ambSig = cfg.sig;

  var host = D0.querySelector('.stApp') || D0.body;
  var cv = D0.createElement('canvas');
  cv.id = 'amb-canvas';
  cv.style.cssText = 'position:fixed;left:0;top:0;width:100vw;height:100vh;z-index:0;pointer-events:none;';
  host.appendChild(cv);
  var ctx = cv.getContext('2d');
  var W = 0, H = 0, DPR = Math.min(W0.devicePixelRatio || 1, 2);

  var mouse = { x: -9999, y: -9999, active: false };
  var trail = [], sparks = [], ripples = [];
  var emojis = [], parts = [];
  var rafId = 0, running = true;

  function rand(a, b) { return a + Math.random() * (b - a); }

  function build() {
    emojis = cfg.spots.map(function (s) {
      return {
        t: s[0], l: s[1], ch: s[2], size: s[3], idle: s[4],
        hx: s[1] / 100 * W, hy: s[0] / 100 * H,
        x: s[1] / 100 * W, y: s[0] / 100 * H,
        vx: 0, vy: 0, ph: Math.random() * 6.28, near: 0, tilt: 0
      };
    });
    var n = Math.min(80, Math.floor(W * H / 17000));
    parts = [];
    for (var i = 0; i < n; i++) {
      parts.push({ x: rand(0, W), y: rand(0, H), vx: rand(-.25, .25), vy: rand(-.25, .25), r: rand(1.2, 2.8) });
    }
  }

  function resize() {
    W = W0.innerWidth; H = W0.innerHeight;
    cv.width = W * DPR; cv.height = H * DPR;
    ctx.setTransform(DPR, 0, 0, DPR, 0, 0);
    build();
  }
  resize();

  function onMove(e) {
    mouse.x = e.clientX; mouse.y = e.clientY; mouse.active = true;
    trail.push({ x: e.clientX, y: e.clientY, life: 1 });
    if (trail.length > 24) { trail.shift(); }
  }
  function onLeave() { mouse.active = false; mouse.x = -9999; mouse.y = -9999; }
  function onDown(e) {
    ripples.push({ x: e.clientX, y: e.clientY, r: 0 });
    for (var i = 0; i < 16; i++) {
      var a = Math.random() * 6.28, sp = rand(1.5, 5);
      sparks.push({ x: e.clientX, y: e.clientY, vx: Math.cos(a) * sp, vy: Math.sin(a) * sp, life: 1, acc: Math.random() < .4 });
    }
  }
  D0.addEventListener('pointermove', onMove, { passive: true });
  D0.addEventListener('pointerdown', onDown, { passive: true });
  D0.addEventListener('mouseleave', onLeave);
  W0.addEventListener('resize', resize);

  function rgba(c, a) { return 'rgba(' + c + ',' + a + ')'; }

  function frame(ts) {
    if (!running) { return; }
    rafId = W0.requestAnimationFrame(frame);
    if (D0.hidden) { return; }

    var t = ts / 1000;
    var F = cfg.fade;
    ctx.clearRect(0, 0, W, H);

    // ---------- cursor glow ----------
    if (mouse.active) {
      var g = ctx.createRadialGradient(mouse.x, mouse.y, 0, mouse.x, mouse.y, 150);
      g.addColorStop(0, rgba(cfg.accent, F * .55));
      g.addColorStop(1, rgba(cfg.accent, 0));
      ctx.fillStyle = g;
      ctx.beginPath(); ctx.arc(mouse.x, mouse.y, 150, 0, 6.283); ctx.fill();
    }

    // ---------- particle network ----------
    var i, j, p, q, dx, dy, d;
    for (i = 0; i < parts.length; i++) {
      p = parts[i];
      if (mouse.active) {
        dx = mouse.x - p.x; dy = mouse.y - p.y; d = Math.sqrt(dx * dx + dy * dy);
        if (d < 200 && d > 1) { p.vx += dx / d * 0.012; p.vy += dy / d * 0.012; }
      }
      p.vx *= 0.985; p.vy *= 0.985;
      var sp = Math.sqrt(p.vx * p.vx + p.vy * p.vy);
      if (sp < 0.12) { p.vx += rand(-.02, .02); p.vy += rand(-.02, .02); }
      p.x += p.vx; p.y += p.vy;
      if (p.x < -10) { p.x = W + 10; } else if (p.x > W + 10) { p.x = -10; }
      if (p.y < -10) { p.y = H + 10; } else if (p.y > H + 10) { p.y = -10; }
    }
    ctx.lineWidth = 1;
    for (i = 0; i < parts.length; i++) {
      p = parts[i];
      for (j = i + 1; j < parts.length; j++) {
        q = parts[j];
        dx = p.x - q.x; dy = p.y - q.y; d = dx * dx + dy * dy;
        if (d < 12100) {
          ctx.strokeStyle = rgba(cfg.rgb, (1 - Math.sqrt(d) / 110) * F * .9);
          ctx.beginPath(); ctx.moveTo(p.x, p.y); ctx.lineTo(q.x, q.y); ctx.stroke();
        }
      }
      if (mouse.active) {
        dx = p.x - mouse.x; dy = p.y - mouse.y; d = Math.sqrt(dx * dx + dy * dy);
        if (d < 180) {
          ctx.strokeStyle = rgba(cfg.accent, (1 - d / 180) * F * 1.4);
          ctx.beginPath(); ctx.moveTo(p.x, p.y); ctx.lineTo(mouse.x, mouse.y); ctx.stroke();
        }
      }
      ctx.fillStyle = rgba(cfg.rgb, F * 1.1);
      ctx.beginPath(); ctx.arc(p.x, p.y, p.r, 0, 6.283); ctx.fill();
    }

    // ---------- emojis (fixed jagah, cursor se react) ----------
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    for (i = 0; i < emojis.length; i++) {
      var e = emojis[i];
      var ox = 0, oy = 0, rot = 0, sx = 1, sy = 1, k = e.ph;

      if (e.idle === 'bob')        { oy = Math.sin(t * 2 + k) * 14; sy = 1 + Math.sin(t * 4 + k) * .05; }
      else if (e.idle === 'sway')  { rot = Math.sin(t * 1.6 + k) * .45; ox = Math.sin(t * 1.2 + k) * 6; }
      else if (e.idle === 'pulse') { var pu = 1 + Math.max(0, Math.sin(t * 3 + k)) * .28; sx = pu; sy = pu; }
      else if (e.idle === 'spin')  { rot = t * 1.1 + k; }
      else if (e.idle === 'flip')  { sx = Math.cos(t * 1.4 + k); }
      else if (e.idle === 'orbit') { ox = Math.cos(t * 1.1 + k) * 22; oy = Math.sin(t * 1.1 + k) * 22; }

      var tx = e.hx + ox, ty = e.hy + oy;

      // cursor repel + zoom
      var near = 0;
      if (mouse.active) {
        dx = e.x - mouse.x; dy = e.y - mouse.y; d = Math.sqrt(dx * dx + dy * dy);
        if (d < 170 && d > 0.5) {
          near = 1 - d / 170;
          e.vx += dx / d * near * 3.2;
          e.vy += dy / d * near * 3.2;
          e.tilt += (dx / d) * near * .12;
          if (near > .8 && Math.random() < .25) {
            sparks.push({ x: e.x, y: e.y, vx: rand(-2, 2), vy: rand(-2, 2), life: 1, acc: Math.random() < .5 });
          }
        }
      }
      e.near += (near - e.near) * .18;
      e.vx += (tx - e.x) * .045; e.vy += (ty - e.y) * .045;
      e.vx *= .86; e.vy *= .86;
      e.x += e.vx; e.y += e.vy;
      e.tilt *= .9;

      var scale = 1 + e.near * .75;
      var alpha = Math.min(.8, F + e.near * .35);

      ctx.save();
      ctx.translate(e.x, e.y);
      ctx.rotate(rot + e.tilt);
      ctx.scale(sx * scale, sy * scale);
      ctx.globalAlpha = alpha;
      ctx.shadowColor = rgba(cfg.accent, .9);
      ctx.shadowBlur = 6 + e.near * 28;
      ctx.font = e.size + 'px "Segoe UI Emoji","Apple Color Emoji","Noto Color Emoji",sans-serif';
      ctx.fillText(e.ch, 0, 0);
      ctx.restore();
    }

    // ---------- cursor trail ----------
    for (i = trail.length - 1; i >= 0; i--) {
      var tr = trail[i];
      tr.life -= .045;
      if (tr.life <= 0) { trail.splice(i, 1); continue; }
      ctx.fillStyle = rgba(cfg.accent, tr.life * F * 1.3);
      ctx.beginPath(); ctx.arc(tr.x, tr.y, 2 + tr.life * 5, 0, 6.283); ctx.fill();
    }

    // ---------- sparks ----------
    for (i = sparks.length - 1; i >= 0; i--) {
      var s = sparks[i];
      s.x += s.vx; s.y += s.vy; s.vx *= .95; s.vy *= .95; s.vy += .04; s.life -= .03;
      if (s.life <= 0) { sparks.splice(i, 1); continue; }
      ctx.fillStyle = rgba(s.acc ? cfg.accent : cfg.rgb, s.life * Math.min(.9, F * 2));
      ctx.beginPath(); ctx.arc(s.x, s.y, 1.5 + s.life * 2.5, 0, 6.283); ctx.fill();
    }

    // ---------- click ripples ----------
    for (i = ripples.length - 1; i >= 0; i--) {
      var rp = ripples[i];
      rp.r += 5;
      var ra = 1 - rp.r / 190;
      if (ra <= 0) { ripples.splice(i, 1); continue; }
      ctx.strokeStyle = rgba(cfg.accent, ra * .6);
      ctx.lineWidth = 2;
      ctx.beginPath(); ctx.arc(rp.x, rp.y, rp.r, 0, 6.283); ctx.stroke();
    }
  }
  rafId = W0.requestAnimationFrame(frame);

  W0.__ambStop = function () {
    running = false;
    W0.cancelAnimationFrame(rafId);
    D0.removeEventListener('pointermove', onMove);
    D0.removeEventListener('pointerdown', onDown);
    D0.removeEventListener('mouseleave', onLeave);
    W0.removeEventListener('resize', resize);
    if (cv.parentNode) { cv.parentNode.removeChild(cv); }
  };
}

(function () {
  var CFG = __CFG__;
  try {
    var P = window.parent;
    var s = P.document.createElement('script');
    s.textContent = '(' + main.toString() + ')(' + JSON.stringify(CFG) + ');';
    P.document.head.appendChild(s);
    s.remove();
  } catch (e) { console.warn('Ambient animation could not start:', e); }
})();
</script>
"""

_CSS = """
<style>
.ft-wrap { margin-top: 2.5rem; display: flex; justify-content: center; }
.ft-pill {
    position: relative;
    display: flex; align-items: center; gap: 10px;
    padding: 10px 24px;
    border-radius: 999px;
    border: 1px solid rgba(255, 255, 255, .8);
    box-shadow: 0 14px 28px rgba(40, 50, 140, .20), inset 0 2px 0 rgba(255, 255, 255, .7);
    overflow: hidden;
    animation: ftFloat 4.5s ease-in-out infinite;
}
.ft-pill.dark  { background: rgba(255, 255, 255, .16); backdrop-filter: blur(8px); }
.ft-pill.light { background: rgba(255, 255, 255, .70); backdrop-filter: blur(8px); }
.ft-pill::after {
    content: ""; position: absolute; top: 0; bottom: 0; left: -40%; width: 30%;
    background: linear-gradient(100deg, transparent, rgba(255, 255, 255, .7), transparent);
    animation: ftShine 4.5s ease-in-out infinite;
}
.ft-text { margin: 0; font-weight: 700; font-family: 'Outfit', sans-serif; }
.ft-pill.dark .ft-text  { color: #fff; }
.ft-pill.light .ft-text { color: #1f2340; }
.ft-heart { display: inline-block; animation: ftBeat 1.2s ease-in-out infinite; }
.ft-logo { max-height: 26px; border-radius: 6px; animation: ftPop 3s ease-in-out infinite; }

@keyframes ftFloat { 0%, 100% { transform: translateY(0); } 50% { transform: translateY(-6px); } }
@keyframes ftShine { 0% { left: -40%; } 60%, 100% { left: 140%; } }
@keyframes ftBeat  { 0%, 100% { transform: scale(1); } 15% { transform: scale(1.35); } 30% { transform: scale(1); } 45% { transform: scale(1.25); } }
@keyframes ftPop   { 0%, 100% { transform: scale(1); } 50% { transform: scale(1.12); } }

@media (prefers-reduced-motion: reduce) {
    .ft-pill, .ft-pill::after, .ft-heart, .ft-logo { animation: none !important; }
}
</style>
"""


def _start_ambient(theme):
    if theme == "dark":   # home: blurple background, safed particles
        cfg = {"rgb": "255,255,255", "accent": "255,170,215", "fade": FADE_DARK}
    else:                 # dashboard: light background, rangeen particles
        cfg = {"rgb": "88,101,242", "accent": "235,69,158", "fade": FADE_LIGHT}
    cfg["spots"] = _SPOTS
    cfg["sig"] = f"{theme}-{cfg['fade']}-{len(_SPOTS)}"
    components.html(_JS.replace("__CFG__", json.dumps(cfg)), height=0)


def _render(theme, logo_url):
    _start_ambient(theme)
    html = (
        f'<div class="ft-wrap"><div class="ft-pill {theme}">'
        '<p class="ft-text">Created with <span class="ft-heart">❤️</span> by Team</p>'
        f"<img class='ft-logo' src='{logo_url}' />"
        "</div></div>"
    )
    st.markdown(" ".join(_CSS.split()) + html, unsafe_allow_html=True)


def footer_home():
    logo_url = r"https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSBbmMMu43rsWk0V6h7OwJn2OSCKLGCFpCEs0Ch3DZJ5X3i-ytonTeAQO0&s=1024"
    _render("dark", logo_url)


def footer_dashboard():
    logo_url = r"https://upload.wikimedia.org/wikipedia/commons/d/d1/Aarohan_Logo.png"
    _render("light", logo_url)