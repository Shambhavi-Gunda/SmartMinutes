import streamlit as st
import requests

st.set_page_config(
    page_title="MeetingBot — Action Item Extractor",
    page_icon="🤖",
    layout="centered"
)

# ── CSS ──────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=Syne:wght@700;800&family=DM+Sans:wght@400;500;600&display=swap');

/* ── Reset & base ── */
*, *::before, *::after { box-sizing: border-box; }

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
    background-color: #080b12 !important;
    color: #e2e8f0;
}

.main .block-container {
    padding-top: 2rem;
    padding-bottom: 4rem;
    max-width: 780px;
}

/* ── Hero ── */
.hero {
    text-align: center;
    padding: 3.5rem 1rem 2.5rem;
    position: relative;
}

.hero-eyebrow {
    font-family: 'DM Mono', monospace;
    font-size: 11px;
    letter-spacing: 0.22em;
    text-transform: uppercase;
    color: #4ade80;
    margin-bottom: 1rem;
    opacity: 0.85;
}

.hero h1 {
    font-family: 'Syne', sans-serif;
    font-size: clamp(2.2rem, 6vw, 3.4rem);
    font-weight: 800;
    line-height: 1.08;
    margin: 0 0 1.1rem;
    background: linear-gradient(135deg, #f8fafc 30%, #94a3b8 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
}

.hero-sub {
    font-size: 1rem;
    color: #64748b;
    max-width: 460px;
    margin: 0 auto 1.8rem;
    line-height: 1.65;
}

/* glow ring behind the icon */
.hero-icon {
    font-size: 2.6rem;
    display: block;
    margin-bottom: 1.2rem;
    filter: drop-shadow(0 0 18px rgba(74,222,128,0.45));
    animation: pulse-icon 3s ease-in-out infinite;
}

@keyframes pulse-icon {
    0%, 100% { filter: drop-shadow(0 0 14px rgba(74,222,128,0.35)); transform: translateY(0); }
    50%       { filter: drop-shadow(0 0 28px rgba(74,222,128,0.65)); transform: translateY(-4px); }
}

/* decorative horizontal rule */
.divider-fancy {
    display: flex;
    align-items: center;
    gap: 12px;
    margin: 0.6rem 0 2rem;
    opacity: 0.35;
}
.divider-fancy::before,
.divider-fancy::after {
    content: '';
    flex: 1;
    height: 1px;
    background: linear-gradient(90deg, transparent, #334155, transparent);
}
.divider-dot { width: 4px; height: 4px; border-radius: 50%; background: #4ade80; flex-shrink: 0; }

/* ── Input section ── */
.input-label {
    font-family: 'DM Mono', monospace;
    font-size: 11px;
    letter-spacing: 0.18em;
    text-transform: uppercase;
    color: #475569;
    margin-bottom: 0.4rem;
}

/* Streamlit textarea override */
.stTextArea > div > div > textarea {
    background-color: #0d1117 !important;
    color: #cbd5e1 !important;
    border: 1px solid #1e293b !important;
    border-radius: 10px !important;
    font-family: 'DM Mono', monospace !important;
    font-size: 13px !important;
    line-height: 1.7 !important;
    caret-color: #4ade80;
    transition: border-color 0.25s, box-shadow 0.25s;
    padding: 14px 16px !important;
}

.stTextArea > div > div > textarea:focus {
    border-color: #4ade80 !important;
    box-shadow: 0 0 0 3px rgba(74,222,128,0.10) !important;
    outline: none !important;
}

/* disabled textarea (sample mode) */
.stTextArea > div > div > textarea:disabled {
    opacity: 0.65 !important;
    cursor: default !important;
}

/* ── Checkboxes ── */
.stCheckbox label {
    color: #94a3b8 !important;
    font-size: 0.88rem !important;
}

/* ── Primary button ── */
.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, #16a34a 0%, #4ade80 100%) !important;
    color: #030712 !important;
    font-family: 'Syne', sans-serif !important;
    font-weight: 700 !important;
    font-size: 0.95rem !important;
    letter-spacing: 0.04em !important;
    border: none !important;
    border-radius: 10px !important;
    padding: 0.65rem 2rem !important;
    transition: transform 0.15s, box-shadow 0.2s, filter 0.2s !important;
    box-shadow: 0 4px 20px rgba(74,222,128,0.25) !important;
}

.stButton > button[kind="primary"]:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 32px rgba(74,222,128,0.4) !important;
    filter: brightness(1.08) !important;
}

.stButton > button[kind="primary"]:active {
    transform: translateY(0) !important;
}

/* ── Spinner ── */
.stSpinner > div { border-top-color: #4ade80 !important; }

/* ── Section heading ── */
.section-title {
    font-family: 'Syne', sans-serif;
    font-size: 1.15rem;
    font-weight: 700;
    color: #f1f5f9;
    margin: 0.2rem 0 1rem;
    display: flex;
    align-items: center;
    gap: 0.5rem;
}

/* ── Summary box ── */
.summary-box {
    background: #0d1117;
    border: 1px solid #1e293b;
    border-radius: 12px;
    padding: 1.25rem 1.5rem;
    color: #94a3b8;
    font-size: 0.92rem;
    line-height: 1.75;
    margin-bottom: 2rem;
}

/* ── Action cards ── */
.cards-wrapper {
    display: flex;
    flex-direction: column;
    gap: 0;
}

.action-card {
    background: #0d1117;
    border: 1px solid #1e293b;
    border-left: 3px solid;
    border-radius: 12px;
    padding: 1.1rem 1.4rem;
    margin-bottom: 10px;
    position: relative;
    transition: transform 0.2s, box-shadow 0.2s, border-color 0.2s;
    animation: card-in 0.4s ease both;
}

.action-card:hover {
    transform: translateX(4px);
    box-shadow: -6px 0 24px -6px var(--glow-color);
    border-left-width: 4px;
}

@keyframes card-in {
    from { opacity: 0; transform: translateY(12px); }
    to   { opacity: 1; transform: translateY(0); }
}

/* stagger delays */
.action-card:nth-child(1) { animation-delay: 0.05s; }
.action-card:nth-child(2) { animation-delay: 0.12s; }
.action-card:nth-child(3) { animation-delay: 0.19s; }
.action-card:nth-child(4) { animation-delay: 0.26s; }
.action-card:nth-child(5) { animation-delay: 0.33s; }
.action-card:nth-child(6) { animation-delay: 0.40s; }

/* priority variants */
.priority-high  { border-left-color: #f87171; --glow-color: rgba(248,113,113,0.3); }
.priority-medium{ border-left-color: #fbbf24; --glow-color: rgba(251,191,36,0.3); }
.priority-low   { border-left-color: #4ade80; --glow-color: rgba(74,222,128,0.3); }

.card-task {
    font-family: 'DM Sans', sans-serif;
    font-weight: 600;
    font-size: 0.95rem;
    color: #f1f5f9;
    margin-bottom: 0.6rem;
    line-height: 1.45;
}

.tags-row { display: flex; flex-wrap: wrap; gap: 6px; }

.tag {
    display: inline-flex;
    align-items: center;
    gap: 4px;
    background: #161d2b;
    border: 1px solid #1e293b;
    border-radius: 6px;
    padding: 3px 10px;
    font-family: 'DM Mono', monospace;
    font-size: 11.5px;
    color: #64748b;
}

.priority-badge-high   { color: #f87171; border-color: rgba(248,113,113,0.25); background: rgba(248,113,113,0.07); }
.priority-badge-medium { color: #fbbf24; border-color: rgba(251,191,36,0.25);  background: rgba(251,191,36,0.07);  }
.priority-badge-low    { color: #4ade80; border-color: rgba(74,222,128,0.25);  background: rgba(74,222,128,0.07);  }

/* ── Streamlit native widget fixes ── */
div[data-testid="stDecoration"] { display: none !important; }

/* st.success / st.warning / st.error */
div[data-testid="stAlert"] {
    border-radius: 10px !important;
    font-size: 0.88rem !important;
}

/* st.divider */
hr { border-color: #1e293b !important; margin: 1.6rem 0 !important; }

/* expander */
details {
    background: #0d1117 !important;
    border: 1px solid #1e293b !important;
    border-radius: 10px !important;
    padding: 0.25rem 1rem !important;
}
details summary { color: #475569 !important; font-size: 0.85rem !important; }

/* ── Footer ── */
.footer {
    text-align: center;
    margin-top: 3.5rem;
    font-family: 'DM Mono', monospace;
    font-size: 11px;
    letter-spacing: 0.12em;
    color: #1e293b;
}
</style>
""", unsafe_allow_html=True)

# ── Hero ─────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
    <span class="hero-icon">🤖</span>
    <p class="hero-eyebrow">AI-Powered Meeting Intelligence</p>
    <h1>Turn Chaos Into<br>Clear Action</h1>
    <p class="hero-sub">
        Paste any meeting transcript and MeetingBot extracts every
        action item, assigns owners, sets deadlines — and sends the
        summary straight to your inbox.
    </p>
</div>
<div class="divider-fancy">
    <div class="divider-dot"></div>
    <div class="divider-dot"></div>
    <div class="divider-dot"></div>
</div>
""", unsafe_allow_html=True)

# ── Sample Transcript ─────────────────────────────────────────────────────────
SAMPLE_TRANSCRIPT = """Sarah: Alright team, let's get started. We need to finalize the Q3 roadmap by end of week.
James: I can take ownership of the mobile onboarding redesign. Should be done by Friday.
Sarah: Perfect. James, also loop in design by Wednesday so they have time to review.
James: Got it.
Priya: I'll handle the API rate limiting fix — that's blocking the enterprise clients. I can get that out by Thursday.
Sarah: Great. What about the dashboard analytics feature?
Tom: I'll start the backend work today. Realistically, it'll take until next Tuesday.
Sarah: Okay, Tom — make sure you sync with Priya on the API changes before you finalize the schema.
Tom: Will do.
Sarah: One more thing — someone needs to update the internal docs for the new auth flow. Any volunteers?
Priya: I can do that, but I'll need until next Monday.
Sarah: Works for me. Let's sync again Thursday to check progress. Thanks everyone."""

# ── Input ─────────────────────────────────────────────────────────────────────
st.markdown('<p class="input-label">📄 Transcript</p>', unsafe_allow_html=True)

use_sample = st.checkbox("Use sample transcript (great for demo!)", value=True)

if use_sample:
    transcript = SAMPLE_TRANSCRIPT
    char_count = len(transcript)
    st.text_area(
        "transcript_display",
        value=transcript,
        height=230,
        disabled=True,
        label_visibility="collapsed"
    )
else:
    transcript = st.text_area(
        "transcript_input",
        placeholder="Sarah: Let's finalize the roadmap by end of week...",
        height=230,
        label_visibility="collapsed"
    )
    char_count = len(transcript)

# Character count
char_color = "#4ade80" if char_count > 50 else "#475569"
st.markdown(
    f'<p style="text-align:right; font-family:\'DM Mono\',monospace; '
    f'font-size:11px; color:{char_color}; margin-top:-8px;">'
    f'{char_count:,} chars</p>',
    unsafe_allow_html=True
)

send_email = st.checkbox("📧 Send email summary after extraction", value=True)

st.markdown("<div style='height:1rem'></div>", unsafe_allow_html=True)

# ── Extract Button ────────────────────────────────────────────────────────────
col1, col2, col3 = st.columns([1, 2, 1])
with col2:
    run = st.button(
        "⚡  Extract Action Items",
        use_container_width=True,
        type="primary"
    )

# ── Processing ────────────────────────────────────────────────────────────────
if run:
    if not transcript.strip():
        st.warning("Please paste a transcript or enable the sample.")
    else:
        with st.spinner("Analyzing transcript with AI..."):
            try:
                response = requests.post(
                    "http://localhost:8000/extract",
                    json={
                        "transcript": transcript,
                        "post_to_slack": send_email
                    },
                    timeout=60
                )

                data = response.json()

                if response.status_code != 200:
                    st.error(data.get("detail", "Something went wrong."))
                    st.stop()

                # ── Summary ──
                st.markdown("<div style='height:1.2rem'></div>", unsafe_allow_html=True)
                st.markdown('<p class="section-title">📋 Meeting Summary</p>', unsafe_allow_html=True)
                st.markdown(
                    f'<div class="summary-box">{data.get("meeting_summary", "")}</div>',
                    unsafe_allow_html=True
                )

                # ── Action Items ──
                items = data.get("action_items", [])
                st.markdown(
                    f'<p class="section-title">✅ Action Items '
                    f'<span style="font-size:0.75rem;font-family:\'DM Mono\',monospace;'
                    f'color:#475569;font-weight:400">({len(items)} found)</span></p>',
                    unsafe_allow_html=True
                )

                if not items:
                    st.info("No action items found.")
                else:
                    priority_class = {"High": "priority-high", "Medium": "priority-medium", "Low": "priority-low"}
                    priority_emoji = {"High": "🔴", "Medium": "🟡", "Low": "🟢"}
                    badge_class    = {"High": "priority-badge-high", "Medium": "priority-badge-medium", "Low": "priority-badge-low"}

                    cards_html = '<div class="cards-wrapper">'
                    for item in items:
                        p     = item.get("priority", "Medium")
                        css   = priority_class.get(p, "priority-medium")
                        emoji = priority_emoji.get(p, "⚪")
                        badge = badge_class.get(p, "priority-badge-medium")
                        cards_html += f"""
<div class="action-card {css}">
  <div class="card-task">{item['task']}</div>
  <div class="tags-row">
    <span class="tag">👤 {item['owner']}</span>
    <span class="tag">📅 {item['deadline']}</span>
    <span class="tag {badge}">{emoji} {p} Priority</span>
  </div>
</div>"""
                    cards_html += '</div>'
                    st.markdown(cards_html, unsafe_allow_html=True)

                if send_email:
                    st.success("✅ Email summary sent successfully!")

                with st.expander("🔍 Raw JSON Output"):
                    st.json(data)

            except requests.exceptions.ConnectionError:
                st.error(
                    "❌ Can't connect to FastAPI backend.\n\n"
                    "Run:  `uvicorn main:app --reload`"
                )
            except Exception as e:
                st.error(f"❌ Something went wrong:\n\n{str(e)}")

# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown(
    '<p class="footer">MEETINGBOT · POWERED BY CLAUDE · NO MORE DROPPED BALLS</p>',
    unsafe_allow_html=True
)