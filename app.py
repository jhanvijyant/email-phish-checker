import html
from datetime import datetime
from string import Template

import streamlit as st

from email_checker.explain import URL_RE, explain
from predict import check

st.set_page_config(page_title="Phish Lens", layout="centered")

SAMPLES = {
    "Phishing SMS": "Your account will be locked in 24 hours. Verify now at http://paypa1.com/login",
    "Legit meeting": "Hi team, the meeting has moved to 3pm. See you in the room.",
    "Bank OTP": "Your OTP for login is 482913. Do not share it with anyone.",
    "Shortened link": "Your parcel is held. Track here: https://bit.ly/abc123 urgent action needed",
}

FONT = '"Inter", "Segoe UI", system-ui, -apple-system, sans-serif'
MONO = '"JetBrains Mono", "Cascadia Code", Consolas, monospace'

LIGHT = {
    "bg": "#fbfbfd", "grid": "#eeeef4", "card": "#ffffff", "border": "#e6e6ee",
    "text": "#0f172a", "muted": "#64748b", "body": "#475569",
    "accent": "#7f1d2d", "accent_dark": "#5e1421", "accent_soft": "#f9eef0",
    "cyan": "#0e7490", "glow": "rgba(127,29,45,.10)",
    "input_bg": "#f8fafc", "input_border": "#e2e8f0", "input_text": "#0f172a",
    "sec_text": "#334155", "shadow": "rgba(15,23,42,.16)", "track": "rgba(0,0,0,.08)",
    "sign_bg": "#ffffff", "term_bg": "#0b1020", "term_text": "#7dd3fc",
    "good_bg": "#ecfdf3", "good_text": "#166534",
    "mid_bg": "#fffbeb", "mid_text": "#92400e",
    "bad_bg": "#fef2f2", "bad_text": "#991b1b",
    "gauge_bad": "#dc2626", "gauge_mid": "#f59e0b", "gauge_good": "#16a34a",
}

DARK = {
    "bg": "#0b0d12", "grid": "#161a23", "card": "#121621", "border": "#252c3b",
    "text": "#f1f5f9", "muted": "#8b96a8", "body": "#cbd5e1",
    "accent": "#ff4d6d", "accent_dark": "#d62c50", "accent_soft": "#2a1219",
    "cyan": "#22d3ee", "glow": "rgba(255,77,109,.14)",
    "input_bg": "#0f131c", "input_border": "#2a3242", "input_text": "#f1f5f9",
    "sec_text": "#e2e8f0", "shadow": "rgba(0,0,0,.55)", "track": "rgba(255,255,255,.10)",
    "sign_bg": "#161b26", "term_bg": "#05070c", "term_text": "#67e8f9",
    "good_bg": "#0f2a1c", "good_text": "#86efac",
    "mid_bg": "#2b2110", "mid_text": "#fcd34d",
    "bad_bg": "#2d1214", "bad_text": "#fca5a5",
    "gauge_bad": "#ff4d6d", "gauge_mid": "#fcd34d", "gauge_good": "#86efac",
}

CSS_TEMPLATE = Template("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&family=JetBrains+Mono:wght@400;600&display=swap');

#MainMenu, footer, header {visibility: hidden;}
[data-testid="stHeaderActionElements"], h1 a, h2 a, h3 a {display: none !important;}

.stApp {
  background-color: $bg;
  background-image:
    radial-gradient(circle at 12% 8%, $glow, transparent 35%),
    radial-gradient(circle at 90% 0%, rgba(34,211,238,.07), transparent 32%),
    linear-gradient($grid 1px, transparent 1px),
    linear-gradient(90deg, $grid 1px, transparent 1px);
  background-size: auto, auto, 44px 44px, 44px 44px;
}
.stApp, .stApp p, .stApp label, .stApp h1, .stApp h2, .stApp h3, .stApp h4,
.stApp textarea, .stApp button, [data-testid="stCaptionContainer"] {
  font-family: $font !important;
}
.stApp p, .stApp label { color: $body; }
[data-testid="stCaptionContainer"] { color: $muted !important; }

/* Theme switch */
div[role="radiogroup"] {
  background: $card; border: 1px solid $border; border-radius: 999px; padding: 3px;
  width: fit-content; margin-left: auto;
}
div[role="radiogroup"] label { border-radius: 999px; padding: .25rem .9rem !important; margin: 0 !important; cursor: pointer; }
div[role="radiogroup"] label p { color: $sec_text !important; font-weight: 600; font-size: .85rem; }
div[role="radiogroup"] label:has(input:checked) { background: $accent; }
div[role="radiogroup"] label:has(input:checked) p { color: #ffffff !important; }
div[role="radiogroup"] > label > div:first-child { display: none !important; }

.hero { text-align: center; padding: 1.2rem 0 .6rem; }
.pill {
  display: inline-block; font-size: .72rem; font-weight: 600; letter-spacing: .14em;
  text-transform: uppercase; color: $cyan; background: $accent_soft; border: 1px solid $border;
  padding: .3rem .85rem; border-radius: 999px; margin-bottom: .9rem; font-family: $mono !important;
}
.hero h1 { color: $text; font-size: 2.7rem; line-height: 1.1; font-weight: 800; margin: 0; letter-spacing: -.02em; }
.hero h1 span { color: $accent; }
.hero p { color: $body; font-size: 1.02rem; max-width: 620px; margin: .9rem auto 0; line-height: 1.6; }
.shield { width: 60px; height: 60px; margin-bottom: .6rem; }

.stats { display: grid; grid-template-columns: repeat(4, 1fr); gap: .7rem; margin: 1.4rem 0 .6rem; }
.stat { background: $card; border: 1px solid $border; border-radius: 14px; padding: .8rem 1rem; }
.stat .n { font-size: 1.5rem; font-weight: 800; color: $text; }
.stat .l { font-size: .7rem; text-transform: uppercase; letter-spacing: .08em; color: $muted; font-family: $mono !important; }

.features { display: grid; grid-template-columns: repeat(3, 1fr); gap: .7rem; margin-bottom: .6rem; }
.feat { background: $card; border: 1px solid $border; border-radius: 14px; padding: .9rem 1rem; }
.feat .t { font-weight: 700; color: $text; font-size: .98rem; }
.feat .d { color: $muted; font-size: .88rem; margin-top: .25rem; line-height: 1.45; }

div[data-testid="stVerticalBlockBorderWrapper"] {
  background: $card !important; border: 1px solid $border !important; border-radius: 18px;
  box-shadow: 0 14px 40px -16px $shadow; padding: .5rem;
}

div[data-baseweb="textarea"], div[data-baseweb="base-input"], div[data-baseweb="textarea"] > div, textarea {
  background-color: $input_bg !important; color: $input_text !important;
}
div[data-baseweb="textarea"] { border: 1px solid $input_border !important; border-radius: 12px !important; }
div[data-baseweb="textarea"]:focus-within { border-color: $accent !important; box-shadow: 0 0 0 3px $glow; }
textarea { font-size: .98rem !important; }
textarea::placeholder { color: $muted !important; opacity: 1; }

div.stButton > button[kind="primary"], div.stDownloadButton > button {
  background: linear-gradient(135deg, $accent, $accent_dark); border: none; border-radius: 10px;
  color: #ffffff; font-weight: 600; padding: .65rem 1.2rem; width: 100%; box-shadow: 0 8px 22px -8px $accent;
}
div.stButton > button[kind="primary"]:hover, div.stDownloadButton > button:hover { color: #ffffff; filter: brightness(1.08); }

/* Scan button: force white text in both themes (overrides the global .stApp p colour) */
div.stButton > button[kind="primary"] p,
div.stButton > button[kind="primary"] span,
div.stButton > button[kind="primary"]:disabled p,
div.stButton > button[kind="primary"]:disabled span {
  color: #ffffff !important;
  opacity: 1 !important;
}

/* Download button: force readable text in both themes */
div.stDownloadButton > button,
div.stDownloadButton > button p,
div.stDownloadButton > button span {
  color: #ffffff !important;
}
div.stDownloadButton > button:focus { box-shadow: 0 0 0 3px $glow; outline: none; }

div.stButton > button[kind="secondary"] {
  border-radius: 999px; border: 1px solid $input_border; color: $sec_text; background: $card; font-size: .84rem;
}
div.stButton > button[kind="secondary"]:hover { border-color: $cyan; color: $cyan; }

.terminal {
  background: $term_bg; color: $term_text; font-family: $mono; font-size: .82rem; line-height: 1.7;
  border-radius: 12px; padding: .9rem 1.1rem; margin-top: 1rem; border: 1px solid $border;
  white-space: pre-wrap; overflow-x: auto;
}

.result { display: grid; grid-template-columns: 130px 1fr; gap: 1.2rem; align-items: center;
          border-radius: 16px; padding: 1.1rem 1.3rem; margin-top: 1.1rem; }
.gauge { width: 120px; height: 120px; }
.gauge text { font-family: $mono; }
.v-title { font-size: 1.35rem; font-weight: 800; }
.v-sub { font-size: .9rem; margin-top: .25rem; opacity: .9; font-family: $mono; }

.signs { list-style: none; padding: 0; margin: .8rem 0; }
.signs li { padding: .6rem .9rem; border-left: 4px solid #94a3b8; background: $sign_bg;
            margin-bottom: .45rem; border-radius: 8px; color: $text; }
.signs li.danger  { border-left-color: #ef4444; }
.signs li.warning { border-left-color: #f59e0b; }
.signs li.info    { border-left-color: $cyan; }
.signs code { display: block; margin-top: .25rem; font-size: .8rem; color: $muted; word-break: break-all; background: none; font-family: $mono; }

.links { font-family: $mono; font-size: .82rem; color: $body; margin: .3rem 0; word-break: break-all; }
.muted { color: $muted; font-size: .92rem; }

/* History: verdict on its own line, preview below */
.history { background: $card; border: 1px solid $border; border-radius: 14px; padding: .9rem 1.1rem; margin-top: 1.2rem; }
.history h4 { color: $text; margin: 0 0 .4rem; font-size: .95rem; font-weight: 700; }
.history .row {
  display: grid; grid-template-columns: 72px 1fr 44px; gap: .7rem; align-items: start;
  padding: .55rem 0; border-top: 1px solid $border; font-size: .85rem;
}
.history .row:first-of-type { border-top: none; }
.history .time { font-family: $mono; color: $muted; padding-top: .1rem; }
.history .verdict { display: block; font-weight: 600; font-size: .85rem; }
.history .prev { display: block; color: $body; white-space: normal; line-height: 1.45; }
.history .pct { font-family: $mono; color: $muted; text-align: right; }

@media (max-width: 720px) {
  .features, .stats { grid-template-columns: 1fr 1fr; }
  .result { grid-template-columns: 1fr; justify-items: center; text-align: center; }
  .hero h1 { font-size: 2rem; }
}
</style>
""")


def build_css(p: dict) -> str:
    return CSS_TEMPLATE.substitute(p, font=FONT, mono=MONO)


def gauge_svg(prob: float, color: str, track: str) -> str:
    circ = 339.29  # 2 * pi * 54
    dash = prob * circ
    return f"""
<svg class="gauge" viewBox="0 0 120 120">
  <circle cx="60" cy="60" r="54" fill="none" stroke="{track}" stroke-width="10"/>
  <circle cx="60" cy="60" r="54" fill="none" stroke="{color}" stroke-width="10"
          stroke-linecap="round" stroke-dasharray="{dash:.1f} {circ}"
          transform="rotate(-90 60 60)"/>
  <text x="60" y="66" text-anchor="middle" font-size="20" font-weight="700" fill="{color}">{prob:.0%}</text>
</svg>"""


def scan_log(message: str, urls: list, findings: list, prob: float, verdict: str) -> str:
    lines = [
        f"> parsing input ............ {len(message.split())} tokens",
        f"> extracting links ......... {len(urls)} found",
        f"> rule engine .............. {len(findings)} signal(s)",
        f"> classifier score ......... p={prob:.3f}",
        f"> verdict .................. {verdict.upper()}",
    ]
    return html.escape("\n".join(lines))


def build_report(message: str, result: dict, findings: list, urls: list) -> str:
    out = [
        "PHISH LENS REPORT",
        f"Generated: {datetime.now():%Y-%m-%d %H:%M}",
        "-" * 40,
        f"Verdict: {result['verdict']}",
        f"Model score: {result['probability']:.1%}",
        "",
        "Warning signs:",
    ]
    out += [f"  [{lvl.upper()}] {msg}" + (f" ({ev})" if ev else "") for lvl, msg, ev in findings] or ["  none"]
    out += ["", "Links found:"] + ([f"  {u}" for u in urls] or ["  none"])
    out += ["", "Message:", message, "", "Note: the model score and rule signs are separate checks."]
    return "\n".join(out)


# ---------- theme ----------
_, top_r = st.columns([3, 2])
with top_r:
    theme = st.radio("Theme", ["Light", "Dark"], horizontal=True, label_visibility="collapsed", key="theme")
P = DARK if theme == "Dark" else LIGHT

st.markdown(build_css(P), unsafe_allow_html=True)

SHIELD_SVG = f"""
<svg class="shield" viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg">
  <path d="M32 4 L56 12 V30 C56 46 46 56 32 61 C18 56 8 46 8 30 V12 Z" fill="{P['accent_soft']}" stroke="{P['accent']}" stroke-width="2.5"/>
  <path d="M22 32 L29 39 L43 25" stroke="{P['cyan']}" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/>
</svg>
"""

st.markdown(
    f"""
<div class="hero">
  {SHIELD_SVG}
  <div class="pill">phish lens // v2</div>
  <h1>Check any message <span>before you click</span></h1>
  <p>Paste an email or SMS. A trained classifier scores the wording, and rule-based
     checks flag suspicious links and phrases.</p>
</div>
<div class="features">
<div class="feat"><div class="t">Model score</div><div class="d">Estimates how phishing-like the wording is.</div></div>
  <div class="feat"><div class="t">Link inspector</div><div class="d">Lookalike domains, raw IPs, shorteners, plain HTTP.</div></div>
  <div class="feat"><div class="t">Runs locally</div><div class="d">Your text stays on this machine. No link is opened.</div></div>
</div>
""",
    unsafe_allow_html=True,
)


def load_sample(text: str) -> None:
    st.session_state["message"] = text


if "message" not in st.session_state:
    st.session_state["message"] = ""
st.session_state.setdefault("history", [])
st.session_state.setdefault("last", None)

with st.container(border=True):
    message = st.text_area(
        "Message",
        key="message",
        height=150,
        placeholder="Paste an email or SMS here...",
        label_visibility="collapsed",
    )

    st.caption("Try a sample")
    cols = st.columns(len(SAMPLES))
    for col, (label, text) in zip(cols, SAMPLES.items()):
        col.button(label, key=f"sample_{label}", type="secondary", on_click=load_sample, args=(text,))

    clicked = st.button("Scan message", type="primary")

if clicked:
    if not message.strip():
        st.info("Enter some text to scan.")
    else:
        result = check(message)
        findings = explain(message)
        urls = sorted({u.rstrip(".,;:)") for u in URL_RE.findall(message)})
        st.session_state["last"] = {
            "message": message, "result": result, "findings": findings, "urls": urls,
        }
        st.session_state["history"].insert(0, {
            "time": datetime.now().strftime("%H:%M:%S"),
            "verdict": result["verdict"],
            "prob": result["probability"],
            "preview": message.strip().replace("\n", " ")[:60],
        })
        st.session_state["history"] = st.session_state["history"][:5]

last = st.session_state["last"]
if last:
    msg, result, findings, urls = last["message"], last["result"], last["findings"], last["urls"]
    prob = result["probability"]
    verdict = result["verdict"]
    tone = {"Likely phishing/spam": "bad", "Suspicious": "mid"}.get(verdict, "good")
    risk = "HIGH" if prob >= 0.8 else "ELEVATED" if prob >= 0.5 else "LOW"

    st.markdown(
        f"""
<div class="stats">
  <div class="stat"><div class="n">{len(msg.split())}</div><div class="l">words</div></div>
  <div class="stat"><div class="n">{len(urls)}</div><div class="l">links</div></div>
  <div class="stat"><div class="n">{len(findings)}</div><div class="l">signals</div></div>
  <div class="stat"><div class="n">{risk}</div><div class="l">risk</div></div>
</div>
""",
        unsafe_allow_html=True,
    )

    st.markdown(
        f"""
<div class="result" style="background:{P[tone + '_bg']}; color:{P[tone + '_text']};">
  {gauge_svg(prob, P['gauge_' + {'bad': 'bad', 'mid': 'mid', 'good': 'good'}[tone]], P['track'])}
  <div>
    <div class="v-title">{html.escape(verdict)}</div>
    <div class="v-sub">model score {prob:.1%} · threshold 0.5</div>
  </div>
</div>
""",
        unsafe_allow_html=True,
    )

    st.markdown(
        f'<div class="terminal">{scan_log(msg, urls, findings, prob, verdict)}</div>',
        unsafe_allow_html=True,
    )

    if urls:
        st.markdown("**Links found**")
        for u in urls:
            st.markdown(f'<div class="links">{html.escape(u)}</div>', unsafe_allow_html=True)

    if findings:
        items = "".join(
            f'<li class="{lvl}">{html.escape(m)}'
            + (f"<code>{html.escape(ev)}</code>" if ev else "")
            + "</li>"
            for lvl, m, ev in findings
        )
        st.markdown(f'<ul class="signs">{items}</ul>', unsafe_allow_html=True)
    else:
        st.markdown('<p class="muted">No rule-based warning signs found.</p>', unsafe_allow_html=True)

    st.download_button(
        "Download report",
        data=build_report(msg, result, findings, urls),
        file_name="phish_lens_report.txt",
        mime="text/plain",
    )

if st.session_state["history"]:
    rows = []
    for h in st.session_state["history"]:
        h_tone = {"Likely phishing/spam": "bad", "Suspicious": "mid"}.get(h["verdict"], "good")
        rows.append(
            f'<div class="row">'
            f'<span class="time">{h["time"]}</span>'
            f'<span class="prev"><span class="verdict" style="color:{P[h_tone + "_text"]}">'
            f'{html.escape(h["verdict"])}</span>{html.escape(h["preview"])}</span>'
            f'<span class="pct">{h["prob"]:.0%}</span>'
            f"</div>"
        )
    st.markdown(
        f'<div class="history"><h4>Recent scans</h4>{"".join(rows)}</div>',
        unsafe_allow_html=True,
    )