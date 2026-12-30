"""PyLearn: web page for the Python-loop misconception agent."""

import html
import re
from datetime import datetime

import streamlit as st
import streamlit.components.v1 as components

from agent.agent import analyze_answer
from agent.feedback import MISCONCEPTIONS, SHORT_NAMES
from agent.samples import PROBLEMS
from agent.interpreter import run_program
from agent.rule_matcher import simulate_misconceptions
from agent.teaching import walkthrough, lesson_for
from agent import llm

st.set_page_config(page_title="PyLearn: Python loop tutor",
                   page_icon="🔍", layout="wide")

LEVEL_LETTER = {"Easy": "E", "Medium": "M", "Hard": "H", "Custom": "✎"}
CUSTOM = {"id": "custom", "level": "Custom", "title": "Your own code",
          "summary": "Paste any short loop program and a student's predicted output.",
          "code": "for i in range(3):\n    print(i)"}
ALL_PROBLEMS = PROBLEMS + [CUSTOM]
BY_ID = {p["id"]: p for p in ALL_PROBLEMS}

# ------------------------------------------------------------------ styling
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

html, body, [class*="css"], .stMarkdown, button, input, textarea { font-family: 'Inter', sans-serif; }
header[data-testid="stHeader"], footer, #MainMenu { display: none !important; }
.block-container { padding: 1rem 1.6rem 2rem 1.6rem !important; max-width: 1500px; }

/* cards */
.st-key-topbar, .st-key-strip, .st-key-left, .st-key-mid, .st-key-right {
  background: #fff; border: 1px solid #e7e8f0 !important; border-radius: 18px;
  box-shadow: 0 1px 2px rgba(20,20,60,.04);
}
.st-key-topbar { padding: .55rem 1.2rem; border-radius: 0 0 18px 18px; }
.st-key-strip { padding: .7rem 1rem; }
.st-key-left, .st-key-mid, .st-key-right { padding: 1.4rem 1.5rem; min-height: 640px; }

/* brand + nav */
.brand { display:flex; align-items:center; gap:.65rem; font-weight:700; font-size:1.3rem;
  color:#1f2333; letter-spacing:-.01em; line-height:1; margin:0; }
.logo { width:38px; height:38px; flex:0 0 38px; border-radius:11px; display:grid; place-items:center; color:#fff;
  font-weight:800; font-size:.95rem; letter-spacing:.02em; line-height:1;
  background: linear-gradient(135deg,#7c3aed,#4f46e5 60%,#2563eb); box-shadow:0 2px 6px rgba(79,70,229,.25); }
.pill-wrap { display:flex; justify-content:flex-end; align-items:center; margin:0; }
.tutor-pill { display:inline-flex; gap:.4rem; align-items:center; background:#5b4cf0; color:#fff;
  padding:.45rem .95rem; border-radius:999px; font-weight:600; font-size:.88rem; line-height:1.2;
  white-space:nowrap; box-shadow:0 2px 6px rgba(91,76,240,.25); }
.st-key-topbar [data-testid="stElementContainer"] { margin:0 !important; }
/* every navbar column: same height, content centred vertically */
.st-key-topbar [data-testid="stHorizontalBlock"] { align-items:center !important; }
.st-key-topbar [data-testid="stColumn"] { display:flex !important; align-items:center !important; }
.st-key-topbar [data-testid="stColumn"] > [data-testid="stVerticalBlock"] { width:100%; gap:0 !important; justify-content:center; }
.st-key-navlinks [data-testid="stElementContainer"], .st-key-navlinks button { align-self:center !important; }
.st-key-topbar [data-testid="stMarkdownContainer"] p,
.st-key-topbar [data-testid="stMarkdownContainer"] div { margin-bottom:0; }
.st-key-topbar hr { display:none; }
.st-key-navlinks { gap:.4rem !important; align-items:center; }
[class*="st-key-nav_"] button { background:transparent !important; border:none !important;
  border-radius:10px !important; box-shadow:none !important; color:#3b3f55 !important;
  font-size:1rem !important; font-weight:500 !important; padding:.5rem 1.1rem !important; min-height:0 !important; }
[class*="st-key-nav_"] button:hover { color:#5b4cf0 !important; background:#f3f2ff !important; }

/* problem strip */
.st-key-level [data-baseweb="select"] > div { background:#5b4cf0; color:#fff; border-radius:12px; border:none; font-weight:600; }
.st-key-level [data-baseweb="select"] svg { fill:#fff; }
.st-key-problem_pills [data-testid="stButtonGroup"] button { border-radius:999px !important; padding:.45rem 1rem !important;
  border:1px solid #e3e4ee !important; background:#fff !important; color:#3b3f55 !important; }
.st-key-problem_pills [data-testid="stButtonGroup"] button[kind$="Active"] {
  border:1.5px solid #8b80f9 !important; background:#f1efff !important; color:#3b2fd0 !important; }

/* text */
.eyebrow { letter-spacing:.18em; font-size:.78rem; font-weight:600; color:#6b6f85; text-transform:uppercase; margin:1.1rem 0 .35rem; }
.ptitle { font-size:1.45rem; font-weight:700; color:#1f2333; display:flex; align-items:center; gap:.7rem; flex-wrap:wrap; }
.badge { font-size:.82rem; font-weight:600; padding:.18rem .7rem; border-radius:999px; }
.badge-Easy { background:#e8f8ef; color:#15803d; border:1px solid #bfe9cf; }
.badge-Medium { background:#e9f7f1; color:#0f766e; border:1px solid #bfe7da; }
.badge-Hard { background:#fdeeee; color:#b42323; border:1px solid #f5c8c8; }
.badge-Custom { background:#f1efff; color:#4c3fd8; border:1px solid #d9d4ff; }
.icon-box { width:52px; height:52px; border-radius:14px; background:#eef0fb; display:grid; place-items:center; font-size:1.5rem; float:left; margin-right:1rem; }
.muted { color:#4b4f63; line-height:1.65; }
.card-head { display:flex; align-items:center; gap:.5rem; font-weight:500; color:#3b3f55; font-size:1.05rem; }

/* buttons */
.stButton button { border-radius:12px; font-weight:600; padding:.5rem 1.1rem; }
.stButton button[kind="primary"] { background:#5b4cf0; border-color:#5b4cf0; }
.stButton button[kind="secondary"] { background:#fff; border:1px solid #dcdde8; color:#2a2d40; }

/* code + inputs */
[data-testid="stCode"] pre, .stTextArea textarea { font-family:'JetBrains Mono', monospace !important; font-size:.95rem; }
[data-testid="stCode"] { border:1px solid #e7e8f0; border-radius:14px; }
.stTextArea textarea { border-radius:12px; }

/* tabs (like Test cases / Console / Run insights) */
.stTabs [data-baseweb="tab-list"] { background:#f1f2f7; border-radius:12px; padding:4px; gap:4px; width:fit-content; }
.stTabs [data-baseweb="tab"] { border-radius:9px; padding:.35rem 1rem; height:auto; }
.stTabs [aria-selected="true"] { background:#fff; box-shadow:0 1px 2px rgba(0,0,0,.06); }
.stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"] { display:none; }

/* result boxes */
.result-card { border:1px solid #e7e8f0; border-radius:14px; padding:1rem 1.1rem; background:#fff; margin-top:.4rem; }
.result-top { display:flex; justify-content:space-between; align-items:center; font-weight:600; margin-bottom:.6rem; }
.pass { background:#e8f8ef; color:#15803d; border:1px solid #bfe9cf; padding:.2rem .7rem; border-radius:999px; font-size:.85rem; }
.fail { background:#fdeeee; color:#b42323; border:1px solid #f5c8c8; padding:.2rem .7rem; border-radius:999px; font-size:.85rem; }
.unsure-pill { background:#fff6e0; color:#a16207; border:1px solid #f6e2a8; padding:.2rem .7rem; border-radius:999px; font-size:.85rem; }
.io-label { letter-spacing:.15em; font-size:.72rem; color:#6b6f85; font-weight:600; margin-bottom:.25rem; }
.io-box { background:#fffbea; border-radius:10px; padding:.55rem .8rem; font-family:'JetBrains Mono', monospace;
  white-space:pre-wrap; font-size:.9rem; min-height:2.3rem; }
.io-box.grey { background:#f4f5fa; }

/* assistant */
.asst-head { display:flex; gap:.9rem; align-items:center; margin-bottom:1rem; }
.asst-icon { width:50px; height:50px; border-radius:14px; background:#eef0fb; display:grid; place-items:center; font-size:1.4rem; }
.chat { display:flex; flex-direction:column; gap:.9rem; max-height:470px; overflow-y:auto; padding-right:.3rem; }
.bubble-user { align-self:flex-end; background:#5b4cf0; color:#fff; border-radius:16px; padding:.75rem 1rem; max-width:85%; }
.bubble-user pre { color:#fff; background:rgba(255,255,255,.12); margin:.35rem 0 0; padding:.4rem .6rem; border-radius:8px;
  font-family:'JetBrains Mono', monospace; font-size:.85rem; white-space:pre-wrap; }
.bubble-bot { align-self:flex-start; background:#fff; border:1px solid #e7e8f0; border-radius:16px; padding:.9rem 1.05rem;
  max-width:92%; color:#2a2d40; line-height:1.6; box-shadow:0 1px 2px rgba(20,20,60,.04); }
.bubble-bot code, .muted code { background:#f1f2f7; padding:.05rem .3rem; border-radius:5px; font-size:.88em; }
.time { font-size:.72rem; opacity:.75; margin-top:.35rem; }
.question { background:#f4f2ff; border-left:3px solid #5b4cf0; border-radius:8px; padding:.6rem .8rem; margin-top:.6rem; }
.tag { display:inline-block; font-size:.75rem; font-weight:600; padding:.15rem .55rem; border-radius:6px; margin-bottom:.4rem; }
.tag-diag { background:#fdeeee; color:#b42323; } .tag-unsure { background:#fff6e0; color:#a16207; } .tag-ok { background:#e8f8ef; color:#15803d; }
.observe { background:#f0f7ff; border-left:3px solid #3b82f6; border-radius:8px; padding:.6rem .8rem; margin-top:.6rem; }
.next-step { font-size:.88rem; color:#4b4f63; margin-top:.6rem; }
.lesson-title { font-weight:700; font-size:1.05rem; margin:.4rem 0 .3rem; }
pre.mini { background:#1f2333; color:#f4f5fa; border-radius:8px; padding:.5rem .7rem; font-size:.82rem;
  font-family:'JetBrains Mono', monospace; white-space:pre-wrap; margin:.2rem 0; }
pre.mini.out { background:#fffbea; color:#2a2d40; }
ol.steps { padding-left:1.2rem; margin:.3rem 0; font-size:.9rem; }
ol.steps li { margin:.15rem 0; }
[class*="st-key-ai_msg_"] { background:#fff; border:1px solid #e7e8f0; border-radius:16px; padding:.9rem 1.05rem;
  margin:.4rem 0; box-shadow:0 1px 2px rgba(20,20,60,.04); }
.bubble-user, .bubble-bot { margin-bottom:.8rem; }
.bubble-user { margin-left:auto; width:fit-content; }
.empty-chat { color:#8a8ea3; text-align:center; padding:2.5rem 1rem; }
</style>
""", unsafe_allow_html=True)


def md_inline(text):
    """Escape HTML, then turn `code` and **bold** into tags."""
    text = html.escape(text or "")
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    return re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", text)


# ------------------------------------------------------------------ state
ss = st.session_state
ss.setdefault("chats", {})        # problem id -> list of messages
ss.setdefault("last", {})         # problem id -> last analysis
ss.setdefault("problem", PROBLEMS[0]["id"])
ss.setdefault("custom_code", CUSTOM["code"])
ss.setdefault("ai_history", {})   # problem id -> messages sent to the AI tutor
ss.setdefault("chat_box", "")

def _secrets():
    try:
        return dict(st.secrets)
    except Exception:
        return None


GROQ_KEY = llm.get_api_key(_secrets())
GROQ_MODEL = llm.get_model(_secrets())


def current_code(pid):
    if pid == "custom":
        return ss.get("custom_code", CUSTOM["code"])
    return BY_ID[pid]["code"]


def check_answer(pid):
    prediction = ss.get(f"pred_{pid}", "")
    code = current_code(pid)
    result = analyze_answer(code, prediction)
    ss["last"][pid] = {"result": result, "prediction": prediction}
    now = datetime.now().strftime("%I:%M %p")
    chat = ss["chats"].setdefault(pid, [])
    chat.append({"role": "user", "text": prediction, "time": now})
    chat.append({"role": "bot", "result": result, "time": now})
    if result["output_check"]["status"] == "correct":
        ss["celebrate"] = pid
        ss["celebrations"] = ss.get("celebrations", 0) + 1


def next_problem_id(pid):
    """The next problem in the chosen level, wrapping round to the first."""
    level = ss.get("level", "All levels")
    ids = [p["id"] for p in PROBLEMS if level == "All levels" or p["level"] == level]
    if not ids:
        return None
    if pid not in ids:
        return ids[0]
    return ids[(ids.index(pid) + 1) % len(ids)]


def go_next(pid):
    nxt = next_problem_id(pid)
    if nxt:
        ss["problem"] = nxt
        ss["problem_pills"] = nxt


CONFETTI = """<script>
// burst: %d
(function () {
  const doc = window.parent.document;
  const old = doc.getElementById('pylearn-confetti');
  if (old) old.remove();
  const c = doc.createElement('canvas');
  c.id = 'pylearn-confetti';
  Object.assign(c.style, {position:'fixed', inset:'0', width:'100vw', height:'100vh',
                          pointerEvents:'none', zIndex:'999999'});
  doc.body.appendChild(c);
  const w = c.width = window.parent.innerWidth, h = c.height = window.parent.innerHeight;
  const ctx = c.getContext('2d');
  const colors = ['#5b4cf0','#7c3aed','#22c55e','#f59e0b','#ef4444','#06b6d4','#ec4899'];
  const bits = [];
  // two party poppers, bottom-left and bottom-right, firing inwards
  [[0.05, -1], [0.95, 1]].forEach(([x, side]) => {
    for (let i = 0; i < 110; i++) {
      const angle = (-Math.PI / 2) + side * (-0.15 - Math.random() * 0.55);
      const speed = 11 + Math.random() * 9;
      bits.push({x: w * x, y: h, vx: Math.cos(angle) * speed, vy: Math.sin(angle) * speed,
                 r: 4 + Math.random() * 5, color: colors[(Math.random() * colors.length) | 0],
                 spin: Math.random() * 6, turn: (Math.random() - 0.5) * 0.3,
                 shape: Math.random() < 0.5 ? 'rect' : 'circle'});
    }
  });
  const start = performance.now();
  function frame(t) {
    ctx.clearRect(0, 0, w, h);
    const age = (t - start) / 1000;
    bits.forEach(b => {
      b.vy += 0.32; b.vx *= 0.99; b.x += b.vx; b.y += b.vy; b.spin += b.turn;
      ctx.save(); ctx.globalAlpha = Math.max(0, 1 - age / 3.2);
      ctx.translate(b.x, b.y); ctx.rotate(b.spin); ctx.fillStyle = b.color;
      if (b.shape === 'rect') ctx.fillRect(-b.r, -b.r / 2, b.r * 2, b.r);
      else { ctx.beginPath(); ctx.arc(0, 0, b.r / 1.6, 0, 7); ctx.fill(); }
      ctx.restore();
    });
    if (age < 3.3) requestAnimationFrame(frame); else c.remove();
  }
  requestAnimationFrame(frame);
})();
</script>"""


@st.dialog("🎉 Correct!", width="small")
def correct_dialog(pid):
    nxt = next_problem_id(pid) if pid != "custom" else None
    st.markdown("Great job! Your prediction matches the real output exactly. "
                "You traced the loop correctly. 🥳")
    if nxt:
        nb = BY_ID[nxt]
        st.markdown(f"**Up next:** {html.escape(nb['title'])} · {nb['level']}")
        a, b = st.columns(2)
        stay = a.button("Stay here", key="dlg_stay", width="stretch")
        move = b.button("Next question →", key="dlg_next", type="primary", width="stretch")
        # A dialog reruns on its own; st.rerun() refreshes the whole page and closes it.
        if move:
            go_next(pid)
            st.rerun()
        if stay:
            st.rerun()
    elif st.button("Close", key="dlg_close", width="stretch"):
        st.rerun()


def _ai_reply(pid, user_text):
    """Ask the AI tutor, grounded in verified facts. Returns (text, error)."""
    last = ss["last"][pid]
    code = current_code(pid)
    facts = llm.build_facts(code, last["prediction"], last["result"],
                            walkthrough(code), reveal_output=True)
    history = ss["ai_history"].setdefault(pid, [])
    history.append({"role": "user", "content": user_text})
    text, error = llm.ask_tutor(GROQ_KEY, facts, history, model=GROQ_MODEL)
    if text:
        history.append({"role": "assistant", "content": text})
    else:
        history.pop()
    return text, error


def teach(pid):
    """Detailed beginner lesson: AI if a key is set, otherwise built-in."""
    last = ss["last"].get(pid)
    if not last:
        return
    now = datetime.now().strftime("%I:%M %p")
    chat = ss["chats"].setdefault(pid, [])
    chat.append({"role": "user_text", "text": "📘 Teach me step by step. I'm a beginner.", "time": now})
    diagnosis = last["result"].get("diagnosis") or {}
    label = diagnosis.get("misconception")
    error = None
    if GROQ_KEY:
        text, error = _ai_reply(pid, "Please teach me step by step why my prediction was "
                                     "wrong. I'm a complete beginner.")
        if text:
            chat.append({"role": "ai", "text": text, "time": now})
            return
    chat.append({"role": "lesson", "label": label, "code": current_code(pid),
                 "time": now, "note": error})


def send_chat(pid):
    message = ss.get("chat_box", "").strip()
    ss["chat_box"] = ""
    if not message or not ss["last"].get(pid):
        return
    now = datetime.now().strftime("%I:%M %p")
    chat = ss["chats"].setdefault(pid, [])
    chat.append({"role": "user_text", "text": message, "time": now})
    text, error = _ai_reply(pid, message)
    chat.append({"role": "ai", "text": text or f"⚠️ {error}", "time": now})


def reset(pid):
    ss[f"pred_{pid}"] = ""
    ss["chats"][pid] = []
    ss["ai_history"][pid] = []
    ss["last"].pop(pid, None)
    if pid == "custom":
        ss["custom_code"] = CUSTOM["code"]


def keep_selection():
    """Pills can be clicked off; keep the last chosen problem instead."""
    if ss.get("problem_pills") is None:
        ss["problem_pills"] = ss["problem"]
    ss["problem"] = ss["problem_pills"]


# ------------------------------------------------------------------ top bar
NAV_PAGES = ["Practice", "Misconceptions", "How it works"]
ss.setdefault("page", "Practice")


def go_to(name):
    ss["page"] = name


with st.container(key="topbar"):
    c1, c2, c3 = st.columns([1.3, 2.2, 1.3], vertical_alignment="center")
    with c1:
        st.html('<div class="brand"><div class="logo">PL</div>PyLearn</div>')
    with c2:
        with st.container(key="navlinks", horizontal=True, horizontal_alignment="center",
                          vertical_alignment="center"):
            for i, name in enumerate(NAV_PAGES):
                st.button(name, key=f"nav_{i}", type="tertiary", on_click=go_to,
                          args=(name,), width="content")
    with c3:
        st.html('<div class="pill-wrap"><span class="tutor-pill">✨ AI Tutor · Python loops</span></div>')

page = ss["page"]
active = NAV_PAGES.index(page)
st.markdown(f"""<style>.st-key-nav_{active} button {{ color:#5b4cf0 !important;
  background:#eeecff !important; font-weight:600 !important; }}</style>""",
            unsafe_allow_html=True)

st.write("")

# ================================================================= PAGES
if page == "Misconceptions":
    with st.container(key="left"):
        st.markdown('<div class="ptitle">The 22 misconceptions this tutor can recognise</div>'
                    '<p class="muted">Each one is a "switch" that makes the tutor run code the way '
                    'a student with that belief expects. If exactly one switch reproduces the '
                    "student's answer, that's the diagnosis.</p>", unsafe_allow_html=True)
        for level, prefix in (("Easy: range() and simple for loops", "E"),
                              ("Medium: counters, totals, nested loops", "M"),
                              ("Hard: while, break, continue, changing lists", "H")):
            st.markdown(f'<div class="eyebrow">{level}</div>', unsafe_allow_html=True)
            for label in [l for l in SHORT_NAMES if l.startswith(prefix)]:
                st.markdown(f'<div class="result-card"><b>{label} · {html.escape(SHORT_NAMES[label])}</b>'
                            f'<div class="muted">{md_inline(MISCONCEPTIONS[label])}</div></div>',
                            unsafe_allow_html=True)
    st.stop()

if page == "How it works":
    with st.container(key="left"):
        st.markdown("""
<div class="ptitle">How the tutor decides</div>
<div class="eyebrow">1 · Run the code</div><p class="muted">The tutor runs the program in a small, safe Python interpreter to get the real output. If the prediction matches, it's correct.</p>
<div class="eyebrow">2 · Re-create each mistake</div><p class="muted">It runs the program 22 more times, once per misconception, each time behaving the way a student with that belief expects (e.g. <code>break</code> acts like <code>continue</code>).</p>
<div class="eyebrow">3 · Compare</div><p class="muted">If <b>exactly one</b> of those outputs equals the student's answer, that misconception is named. If none or several match, it says <b>“I'm not sure”</b> instead of guessing.</p>
<div class="eyebrow">4 · Ask one question</div><p class="muted">It writes one follow-up question about the exact line in the student's code that the misconception changed, so the student can see the mistake for themselves.</p>
""", unsafe_allow_html=True)
    st.stop()

# ------------------------------------------------------------------ problem strip
with st.container(key="strip"):
    s1, s2 = st.columns([1, 6], vertical_alignment="center")
    with s1:
        level = st.selectbox("Level", ["All levels", "Easy", "Medium", "Hard"],
                             key="level", label_visibility="collapsed")
    visible = [p for p in ALL_PROBLEMS
               if level == "All levels" or p["level"] == level or p["id"] == "custom"]
    if ss["problem"] not in [p["id"] for p in visible]:
        ss["problem"] = visible[0]["id"]
    ss["problem_pills"] = ss["problem"]
    numbers = {p["id"]: i + 1 for i, p in enumerate(PROBLEMS)}
    with s2:
        st.pills("Problems", [p["id"] for p in visible], key="problem_pills",
                 format_func=lambda pid: (f"{numbers[pid]}. {BY_ID[pid]['title']}  ·  "
                                          f"{LEVEL_LETTER[BY_ID[pid]['level']]}"
                                          if pid in numbers else "✎ Your own code"),
                 label_visibility="collapsed", on_change=keep_selection)

pid = ss["problem"]
problem = BY_ID[pid]
st.write("")

left, mid, right = st.columns([1.05, 1.75, 1.1], gap="small")

# ------------------------------------------------------------------ left: problem
with left, st.container(key="left"):
    number = f"PROBLEM NO {numbers[pid]}" if pid in numbers else "CUSTOM CHECK"
    st.markdown(f"""
<div class="icon-box">📖</div>
<div class="eyebrow" style="margin-top:0">{number}</div>
<div class="ptitle">{html.escape(problem['title'])}
  <span class="badge badge-{problem['level']}">{problem['level']}</span></div>
<div class="eyebrow" style="clear:both">≈ 3 minute check</div>
<div class="eyebrow">Summary</div><div class="muted">{html.escape(problem['summary'])}</div>
<div class="eyebrow">Task</div>
<div class="muted">Read the code <b>without running it</b> and type exactly what it prints,
one printed line per line.</div>
<div class="eyebrow">What happens next</div>
<div class="muted">If the prediction is wrong, the AI tutor works out <b>which belief about loops</b>
would give that exact answer, names it in simple words, and asks one question to help you
spot it. If it can't tell, it says <b>“I'm not sure”</b>.</div>
""", unsafe_allow_html=True)

    # Teacher view: which mistakes this exact code can reveal.
    with st.expander("👩‍🏫 Teacher view: mistakes this code can catch"):
        try:
            real = run_program(current_code(pid))[0]
            sims = simulate_misconceptions(current_code(pid), real)
        except Exception:
            sims = None
        if sims is None:
            st.caption("This code can't be run, so nothing can be checked.")
        elif not sims:
            st.caption("None of the 22 mistakes changes what this code prints, so the "
                       "tutor can only say “I'm not sure” here.")
        else:
            st.caption("A student with each belief would write:")
            for lab, (out, _) in sims.items():
                st.markdown(f"**{lab} · {SHORT_NAMES[lab]}**")
                st.code(out or "(prints nothing)", language=None)

# ------------------------------------------------------------------ middle: code + result
with mid, st.container(key="mid"):
    h1, h2, h3 = st.columns([3, 1.1, 1.6], vertical_alignment="center")
    h1.markdown('<div class="card-head">&lt;/&gt;&nbsp; Code</div>', unsafe_allow_html=True)
    h2.button("↺ Reset", on_click=reset, args=(pid,), width="stretch")
    h3.button("▶ Check answer", type="primary", on_click=check_answer, args=(pid,),
              width="stretch")

    if pid == "custom":
        st.text_area("Code", key="custom_code", height=200, label_visibility="collapsed")
    else:
        st.code(problem["code"], language="python", line_numbers=True)

    st.markdown('<div class="eyebrow">Predicted output</div>', unsafe_allow_html=True)
    st.text_area("Predicted output", key=f"pred_{pid}", height=120,
                 placeholder="Type what you think this prints…", label_visibility="collapsed")

    last = ss["last"].get(pid)
    tab_result, tab_output, tab_insight = st.tabs(["Result", "Real output", "How it decided"])

    with tab_result:
        if not last:
            st.markdown('<div class="muted">Type a prediction and press <b>Check answer</b>.</div>',
                        unsafe_allow_html=True)
        else:
            res = last["result"]
            check = res["output_check"]
            if check["status"] in ("invalid", "unsupported"):
                st.warning(check["message"])
            else:
                if check["status"] == "correct":
                    pill = '<span class="pass">Correct</span>'
                elif res["diagnosis"]["status"] == "diagnosed":
                    pill = '<span class="fail">Incorrect · misconception found</span>'
                else:
                    pill = '<span class="unsure-pill">Incorrect · not sure why</span>'
                st.markdown(f"""
<div class="result-card"><div class="result-top">Your prediction {pill}</div>
<div class="io-label">YOU SAID</div>
<div class="io-box">{html.escape(last['prediction']) or '(blank)'}</div>
{('<div class="muted" style="margin-top:.5rem">' + html.escape(check['note']) + '</div>') if check.get('note') else ''}
</div>""", unsafe_allow_html=True)
                if check["status"] == "correct" and pid != "custom" and next_problem_id(pid):
                    st.button("Next question →", key="next_btn", type="primary",
                              on_click=go_next, args=(pid,), width="stretch")

    with tab_output:
        if not last or last["result"]["output_check"]["status"] not in ("correct", "incorrect"):
            st.markdown('<div class="muted">Check your answer first. The real output unlocks after one try.</div>',
                        unsafe_allow_html=True)
        else:
            out = last["result"]["output_check"]["expected_output"] or "(nothing is printed)"
            st.markdown(f'<div class="result-card"><div class="io-label">REAL OUTPUT</div>'
                        f'<div class="io-box grey">{html.escape(out)}</div></div>',
                        unsafe_allow_html=True)

    with tab_insight:
        if not last or not last["result"].get("simulated"):
            st.markdown('<div class="muted">After a wrong answer, this shows what each misconception '
                        'would have printed, and which one matches.</div>', unsafe_allow_html=True)
        else:
            res = last["result"]
            matched = set(res["diagnosis"].get("candidates") or [])
            rows = "".join(
                f'<tr><td><b>{lab}</b> {html.escape(SHORT_NAMES[lab])}</td>'
                f'<td><div class="io-box grey" style="min-height:0">{html.escape(out) or "(nothing)"}</div></td>'
                f'<td>{"✅ matches" if lab in matched else ""}</td></tr>'
                for lab, out in res["simulated"].items())
            st.markdown(
                '<div class="muted" style="margin-bottom:.5rem">Misconceptions that change this '
                'program\'s output, and what each would print:</div>'
                f'<table style="width:100%;border-collapse:separate;border-spacing:0 6px">{rows}</table>',
                unsafe_allow_html=True)

# ------------------------------------------------------------------ right: assistant
def render_diagnosis(res):
    check = res["output_check"]
    if check["status"] in ("invalid", "unsupported"):
        return f'<span class="tag tag-unsure">Can\'t check this code</span><br>{html.escape(check["message"])}'
    if check["status"] == "correct":
        return '<span class="tag tag-ok">Correct</span><br>Nice! Your prediction matches the real output.'
    d, fb = res["diagnosis"], res["feedback"]
    if d["status"] == "diagnosed":
        head = f'<span class="tag tag-diag">Likely misunderstanding · {html.escape(d["name"])}</span>'
    else:
        head = '<span class="tag tag-unsure">I\'m not sure</span>'
    seen = (f'<div class="observe"><b>Where it goes wrong:</b><br>'
            f'{md_inline(fb["observation"]).replace(chr(10), "<br>")}</div>'
            if fb.get("observation") else "")
    step = (f'<div class="next-step">👉 {md_inline(fb["next_step"])}</div>'
            if fb.get("next_step") else "")
    return (f'{head}<br>{md_inline(fb["explanation"])}{seen}'
            f'<div class="question"><b>Think about this:</b><br>{md_inline(fb["follow_up"])}</div>{step}')


def render_lesson(m):
    lesson = lesson_for(m["label"])
    ex_code, ex_out = lesson["example"]
    steps = walkthrough(m["code"])
    step_items = "".join(f"<li>{md_inline(x)}</li>" for x in steps)
    note = (f'<div class="next-step">AI tutor unavailable, showing the built-in lesson. '
            f'({html.escape(m["note"])})</div>' if m.get("note") else "")
    return f"""<span class="tag tag-ok">Lesson</span>
<div class="lesson-title">{md_inline(lesson['title'])}</div>
<p><b>The idea:</b> {md_inline(lesson['idea'])}</p>
<p><b>Think of it like this:</b> {md_inline(lesson['analogy'])}</p>
<p><b>Tiny example:</b></p>
<pre class="mini">{html.escape(ex_code)}</pre>
<p style="margin:.3rem 0">prints:</p><pre class="mini out">{html.escape(ex_out)}</pre>
<p><b>Now your code, one step at a time</b> (this is exactly what Python does):</p>
<ol class="steps">{step_items}</ol>
<div class="question"><b>Your turn:</b><br>{md_inline(lesson['tip'])} Then change your prediction and press <b>Check answer</b>.</div>
{note}"""


with right, st.container(key="right"):
    st.markdown('<div class="asst-head"><div class="asst-icon">🤖</div><div>'
                '<div class="eyebrow" style="margin:0">AI Assistant</div>'
                '<div style="font-weight:700;font-size:1.25rem">Why was it wrong?</div></div></div>',
                unsafe_allow_html=True)

    messages = ss["chats"].get(pid, [])
    with st.container(height=560, border=False, key="chatbox"):
        if not messages:
            st.markdown('<div class="empty-chat">💬<br>Make a prediction and press <b>Check answer</b>.<br>'
                        "If it's wrong, I'll tell you what you might be thinking, ask you one question, "
                        "and teach you step by step if you want.</div>", unsafe_allow_html=True)
        for i, m in enumerate(messages):
            if m["role"] == "user":
                st.markdown(f'<div class="bubble-user">My prediction:<pre>{html.escape(m["text"]) or "(blank)"}</pre>'
                            f'<div class="time">{m["time"]}</div></div>', unsafe_allow_html=True)
            elif m["role"] == "user_text":
                st.markdown(f'<div class="bubble-user">{html.escape(m["text"])}'
                            f'<div class="time">{m["time"]}</div></div>', unsafe_allow_html=True)
            elif m["role"] == "bot":
                st.markdown(f'<div class="bubble-bot">{render_diagnosis(m["result"])}'
                            f'<div class="time">{m["time"]}</div></div>', unsafe_allow_html=True)
            elif m["role"] == "lesson":
                st.markdown(f'<div class="bubble-bot">{render_lesson(m)}'
                            f'<div class="time">{m["time"]}</div></div>', unsafe_allow_html=True)
            elif m["role"] == "ai":
                with st.container(key=f"ai_msg_{i}"):
                    st.markdown('<span class="tag tag-ok">AI tutor</span>', unsafe_allow_html=True)
                    st.markdown(m["text"])
                    st.caption(f"{m['time']} · explains facts checked by running your code")

    # Keep the chat scrolled to the newest message. The message count is part
    # of the script, so it runs again every time a new message appears.
    components.html(f"""<script>
    // messages: {len(messages)}
    const doc = window.parent.document;
    function scrollChat() {{
      const box = doc.querySelector('.st-key-chatbox');
      if (!box) return;
      let el = box;
      for (let i = 0; i < 4 && el; i++, el = el.parentElement) {{
        if (el.scrollHeight > el.clientHeight + 2) el.scrollTop = el.scrollHeight;
      }}
      box.querySelectorAll('*').forEach(child => {{
        if (child.scrollHeight > child.clientHeight + 2 &&
            getComputedStyle(child).overflowY.match(/auto|scroll/)) {{
          child.scrollTop = child.scrollHeight;
        }}
      }});
    }}
    scrollChat();
    [100, 300, 800].forEach(ms => setTimeout(scrollChat, ms));
    </script>""", height=0)

    last = ss["last"].get(pid)
    can_teach = bool(last) and last["result"]["output_check"]["status"] == "incorrect"
    b1, b2 = st.columns(2)
    b1.button("✨ Get AI hint", type="primary", width="stretch",
              on_click=check_answer, args=(pid,), key="hint_btn")
    b2.button("📘 Teach me step by step", width="stretch", key="teach_btn",
              on_click=teach, args=(pid,), disabled=not can_teach,
              help="A beginner lesson, plus a walk through your code one step at a time.")

    if GROQ_KEY:
        with st.form("chat_form", clear_on_submit=False, border=False):
            c1, c2 = st.columns([5, 1])
            c1.text_input("Ask the tutor", key="chat_box", label_visibility="collapsed",
                          placeholder="Answer the question, or ask anything about this problem…")
            c2.form_submit_button("➤", on_click=send_chat, args=(pid,), disabled=not last,
                                  width="stretch")
    else:
        st.caption("💡 Add a Groq API key to chat with the AI tutor. The built-in lessons work without it.")

# ------------------------------------------------------------------ celebration
# Runs once, right after a correct check: confetti from two party poppers
# and a pop-up that offers the next question.
celebrate_pid = ss.pop("celebrate", None)
if celebrate_pid == pid:
    components.html(CONFETTI % ss.get("celebrations", 0), height=0)
    correct_dialog(pid)
