import json
import os
import time

import streamlit as st
from dotenv import load_dotenv

load_dotenv()

from agent.pipeline import run

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Support Triage Agent",
    page_icon=None,
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── SVG icon helpers ──────────────────────────────────────────────────────────
def _svg(body: str, size: int = 16, color: str = "currentColor") -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" '
        f'viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" '
        f'stroke-linecap="round" stroke-linejoin="round">{body}</svg>'
    )

ICON = {
    "headphones": lambda s=24, c="currentColor": _svg(
        '<path d="M3 18v-6a9 9 0 0 1 18 0v6"/>'
        '<path d="M21 19a2 2 0 0 1-2 2h-1a2 2 0 0 1-2-2v-3a2 2 0 0 1 2-2h3z"/>'
        '<path d="M3 19a2 2 0 0 0 2 2h1a2 2 0 0 0 2-2v-3a2 2 0 0 0-2-2H3z"/>', s, c),
    "credit-card": lambda s=16, c="currentColor": _svg(
        '<rect x="1" y="4" width="22" height="16" rx="2" ry="2"/>'
        '<line x1="1" y1="10" x2="23" y2="10"/>', s, c),
    "settings": lambda s=16, c="currentColor": _svg(
        '<circle cx="12" cy="12" r="3"/>'
        '<path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1-2.83 2.83l-.06-.06'
        'a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-4 0v-.09'
        'A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83-2.83'
        'l.06-.06A1.65 1.65 0 0 0 4.68 15a1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1 0-4h.09'
        'A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 2.83-2.83'
        'l.06.06A1.65 1.65 0 0 0 9 4.68a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 4 0v.09'
        'a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 2.83'
        'l-.06.06A1.65 1.65 0 0 0 19.4 9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 0 4h-.09'
        'a1.65 1.65 0 0 0-1.51 1z"/>', s, c),
    "user": lambda s=16, c="currentColor": _svg(
        '<path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/>'
        '<circle cx="12" cy="7" r="4"/>', s, c),
    "message": lambda s=16, c="currentColor": _svg(
        '<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>', s, c),
    "alert": lambda s=16, c="currentColor": _svg(
        '<circle cx="12" cy="12" r="10"/>'
        '<line x1="12" y1="8" x2="12" y2="12"/>'
        '<line x1="12" y1="16" x2="12.01" y2="16"/>', s, c),
    "check": lambda s=16, c="currentColor": _svg(
        '<path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/>'
        '<polyline points="22 4 12 14.01 9 11.01"/>', s, c),
    "book": lambda s=16, c="currentColor": _svg(
        '<path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/>'
        '<path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/>', s, c),
    "mail": lambda s=16, c="currentColor": _svg(
        '<path d="M4 4h16c1.1 0 2 .9 2 2v12c0 1.1-.9 2-2 2H4c-1.1 0-2-.9-2-2V6'
        'c0-1.1.9-2 2-2z"/><polyline points="22,6 12,13 2,6"/>', s, c),
    "file": lambda s=16, c="currentColor": _svg(
        '<path d="M13 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V9z"/>'
        '<polyline points="13 2 13 9 20 9"/>', s, c),
    "search": lambda s=16, c="currentColor": _svg(
        '<circle cx="11" cy="11" r="8"/>'
        '<line x1="21" y1="21" x2="16.65" y2="16.65"/>', s, c),
    "tag": lambda s=16, c="currentColor": _svg(
        '<path d="M20.59 13.41l-7.17 7.17a2 2 0 0 1-2.83 0L2 12V2h10l8.59 8.59'
        'a2 2 0 0 1 0 2.82z"/><line x1="7" y1="7" x2="7.01" y2="7"/>', s, c),
    "trending": lambda s=16, c="currentColor": _svg(
        '<polyline points="23 6 13.5 15.5 8.5 10.5 1 18"/>'
        '<polyline points="17 6 23 6 23 12"/>', s, c),
}

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    .main-header {
        font-size: 1.75rem;
        font-weight: 700;
        color: #0f172a;
        display: flex;
        align-items: center;
        gap: 0.6rem;
        margin-bottom: 0.2rem;
    }
    .sub-header {
        font-size: 0.9rem;
        color: #64748b;
        margin-bottom: 1.75rem;
        letter-spacing: 0.01em;
    }
    .metric-card {
        background: #f8fafc;
        border-radius: 10px;
        padding: 1rem 1.25rem;
        border: 1px solid #e2e8f0;
    }
    .metric-label {
        font-size: 0.7rem;
        color: #94a3b8;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        font-weight: 600;
        margin-bottom: 0.35rem;
        display: flex;
        align-items: center;
        gap: 0.3rem;
    }
    .metric-value {
        font-size: 1rem;
        font-weight: 700;
        color: #0f172a;
        display: flex;
        align-items: center;
        gap: 0.4rem;
    }
    .escalation-banner {
        background: #fef2f2;
        border-left: 4px solid #ef4444;
        padding: 0.7rem 1rem;
        border-radius: 0 8px 8px 0;
        color: #991b1b;
        font-weight: 600;
        font-size: 0.88rem;
        display: flex;
        align-items: flex-start;
        gap: 0.5rem;
    }
    .clear-banner {
        background: #f0fdf4;
        border-left: 4px solid #22c55e;
        padding: 0.7rem 1rem;
        border-radius: 0 8px 8px 0;
        color: #166534;
        font-weight: 600;
        font-size: 0.88rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }
    .kb-card {
        background: #f8fafc;
        border: 1px solid #e2e8f0;
        border-radius: 8px;
        padding: 0.75rem 1rem;
        margin-bottom: 0.5rem;
    }
    .kb-meta {
        font-size: 0.68rem;
        color: #94a3b8;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        font-weight: 600;
        margin-bottom: 0.2rem;
    }
    .kb-title {
        font-weight: 600;
        font-size: 0.88rem;
        color: #1e293b;
        margin-bottom: 0.3rem;
    }
    .kb-snippet {
        font-size: 0.78rem;
        color: #64748b;
        line-height: 1.5;
    }
    .draft-box {
        background: #f8fafc;
        border: 1px solid #e2e8f0;
        border-radius: 8px;
        padding: 1rem 1.25rem;
        font-size: 0.92rem;
        line-height: 1.65;
        color: #334155;
    }
    .summary-bar {
        background: #f1f5f9;
        border-radius: 8px;
        padding: 0.55rem 1rem;
        margin-top: 0.75rem;
        color: #475569;
        font-size: 0.88rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }
    .section-heading {
        font-size: 0.85rem;
        font-weight: 700;
        color: #1e293b;
        letter-spacing: 0.02em;
        margin-bottom: 0.75rem;
        display: flex;
        align-items: center;
        gap: 0.4rem;
        text-transform: uppercase;
    }
    .stButton > button {
        background-color: #1e293b;
        color: white;
        border: none;
        border-radius: 7px;
        padding: 0.45rem 1.25rem;
        font-weight: 600;
        font-size: 0.88rem;
    }
    .stButton > button:hover {
        background-color: #0f172a;
    }
    .empty-state {
        text-align: center;
        padding: 3rem 0;
        color: #94a3b8;
    }
    .empty-icon {
        margin-bottom: 0.75rem;
        opacity: 0.5;
    }
</style>
""", unsafe_allow_html=True)

# ── Helpers ───────────────────────────────────────────────────────────────────
URGENCY_COLOR = {1: "#22c55e", 2: "#84cc16", 3: "#f59e0b", 4: "#f97316", 5: "#ef4444"}
URGENCY_LABEL = {1: "Low", 2: "Medium-Low", 3: "Medium", 4: "High", 5: "Critical"}

CATEGORY_ICON = {
    "billing":   lambda: ICON["credit-card"](),
    "technical": lambda: ICON["settings"](),
    "account":   lambda: ICON["user"](),
    "general":   lambda: ICON["message"](),
}

SENTIMENT_LABEL = {
    "positive":  "Positive",
    "neutral":   "Neutral",
    "frustrated": "Frustrated",
    "angry":     "Angry",
}


def urgency_badge(score: int) -> str:
    color = URGENCY_COLOR.get(score, "#6b7280")
    label = URGENCY_LABEL.get(score, str(score))
    return (
        f'<span style="background:{color};color:white;padding:3px 10px;'
        f'border-radius:12px;font-size:0.78rem;font-weight:700">'
        f'{score}/5 - {label}</span>'
    )


def load_sample_tickets() -> list[dict]:
    path = os.path.join(os.path.dirname(__file__), "data", "tickets.json")
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def render_result(result: dict):
    cl = result["classification"]
    col1, col2, col3, col4 = st.columns(4)

    cat = cl["category"]
    cat_icon = CATEGORY_ICON.get(cat, lambda: ICON["tag"])()

    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">{ICON["tag"]()} Category</div>
            <div class="metric-value">{cat_icon} {cat.title()}</div>
        </div>""", unsafe_allow_html=True)

    with col2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">{ICON["trending"]()} Urgency</div>
            <div style="margin-top:0.4rem">{urgency_badge(cl["urgency"])}</div>
        </div>""", unsafe_allow_html=True)

    with col3:
        sent = cl["sentiment"]
        sent_color = {"positive": "#22c55e", "neutral": "#64748b",
                      "frustrated": "#f59e0b", "angry": "#ef4444"}.get(sent, "#64748b")
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">{ICON["message"]()} Sentiment</div>
            <div class="metric-value" style="color:{sent_color}">{SENTIMENT_LABEL.get(sent, sent.title())}</div>
        </div>""", unsafe_allow_html=True)

    with col4:
        flag = result["requires_human_review"]
        flag_text = "Escalate to Human" if flag else "Auto-Resolve"
        flag_color = "#ef4444" if flag else "#22c55e"
        flag_icon = ICON["alert"](16, flag_color) if flag else ICON["check"](16, flag_color)
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">{ICON["search"]()} Routing</div>
            <div class="metric-value" style="color:{flag_color}">{flag_icon} {flag_text}</div>
        </div>""", unsafe_allow_html=True)

    st.markdown(f"""
    <div class="summary-bar">
        {ICON["file"]()} <strong>Summary:</strong>&nbsp;{cl["summary"]}
    </div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    col_kb, col_draft = st.columns([1, 1.6])

    with col_kb:
        st.markdown(
            f'<div class="section-heading">{ICON["book"]()} Knowledge Base Sources</div>',
            unsafe_allow_html=True,
        )
        articles = result.get("kb_articles_used", [])
        if articles:
            for a in articles:
                st.markdown(f"""
                <div class="kb-card">
                    <div class="kb-meta">{a.get("category", "general")} &middot; {a["id"]}</div>
                    <div class="kb-title">{a["title"]}</div>
                    <div class="kb-snippet">{a["content"][:160]}...</div>
                </div>""", unsafe_allow_html=True)
        else:
            st.info("No KB articles matched this ticket.")

    with col_draft:
        st.markdown(
            f'<div class="section-heading">{ICON["mail"]()} Draft Response</div>',
            unsafe_allow_html=True,
        )

        if result["requires_human_review"]:
            reason = result.get("escalation_reason", "")
            st.markdown(f"""
            <div class="escalation-banner">
                {ICON["alert"](16, "#991b1b")}
                <div>
                    <div>Escalate - {reason}</div>
                    <div style="font-weight:400;font-size:0.82rem;margin-top:0.15rem">Review this draft carefully before sending.</div>
                </div>
            </div>""", unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div class="clear-banner">
                {ICON["check"](16, "#166534")} Safe to send after quick review
            </div>""", unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        draft = result.get("draft_response", "")
        st.markdown(f'<div class="draft-box">{draft}</div>', unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("Copy Draft", key="copy_draft"):
            st.code(draft, language=None)


# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown(
        f'<div style="display:flex;align-items:center;gap:0.5rem;font-size:1.1rem;'
        f'font-weight:700;color:#0f172a;margin-bottom:0.25rem">'
        f'{ICON["headphones"](20)} Support Triage</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div style="font-size:0.8rem;color:#64748b;margin-bottom:1rem">'
        'AI-powered ticket classification, KB lookup, and response drafting.</div>',
        unsafe_allow_html=True,
    )
    st.markdown("---")

    st.markdown(
        f'<div style="font-size:0.75rem;font-weight:700;color:#1e293b;'
        f'text-transform:uppercase;letter-spacing:0.08em;margin-bottom:0.5rem;'
        f'display:flex;align-items:center;gap:0.3rem">'
        f'{ICON["file"](14)} Sample Tickets</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div style="font-size:0.78rem;color:#64748b;margin-bottom:0.75rem">'
        'Click any ticket to load it into the analyzer.</div>',
        unsafe_allow_html=True,
    )

    tickets = load_sample_tickets()
    for t in tickets:
        if st.button(t["label"], key=f"btn_{t['id']}", use_container_width=True):
            st.session_state["ticket_input"] = t["text"]

    st.markdown("---")

    st.markdown(
        f'<div style="font-size:0.75rem;font-weight:700;color:#1e293b;'
        f'text-transform:uppercase;letter-spacing:0.08em;margin-bottom:0.5rem;'
        f'display:flex;align-items:center;gap:0.3rem">'
        f'{ICON["alert"](14)} Escalation Rules</div>',
        unsafe_allow_html=True,
    )
    st.markdown("""
- Urgency **4 or above** - Human review
- Sentiment **Angry** - Human review
- Otherwise - Auto-resolve eligible
    """)


# ── Main ──────────────────────────────────────────────────────────────────────
st.markdown(
    f'<div class="main-header">{ICON["headphones"](22)} Support Triage Agent</div>',
    unsafe_allow_html=True,
)
st.markdown(
    '<div class="sub-header">Classify &nbsp;&middot;&nbsp; Research &nbsp;&middot;&nbsp; '
    'Draft &nbsp;&middot;&nbsp; Route</div>',
    unsafe_allow_html=True,
)

default_text = st.session_state.get("ticket_input", "")

ticket_input = st.text_area(
    "Paste a support ticket below",
    value=default_text,
    height=160,
    placeholder="e.g. I was charged twice this month and nobody has responded to my emails. I want a refund immediately.",
    key="ticket_text_area",
)

analyze_col, clear_col, _ = st.columns([1.5, 1, 5])
with analyze_col:
    analyze_btn = st.button("Analyze Ticket", use_container_width=True)
with clear_col:
    if st.button("Clear", use_container_width=True):
        st.session_state["ticket_input"] = ""
        st.rerun()

st.markdown("---")

if analyze_btn:
    if not ticket_input.strip():
        st.warning("Please enter a support ticket before analyzing.")
    else:
        with st.spinner("Running triage pipeline..."):
            start = time.time()
            try:
                result = run(ticket_input.strip())
                elapsed = time.time() - start
                st.success(f"Analysis complete in {elapsed:.1f}s")
                render_result(result)

                with st.expander("View Raw JSON"):
                    st.json(result)

            except Exception as e:
                st.error(f"Pipeline error: {e}")
                st.exception(e)
else:
    st.markdown(f"""
    <div class="empty-state">
        <div class="empty-icon">{ICON["headphones"](40)}</div>
        <div style="font-size:1rem;color:#475569;margin-top:0.5rem">
            Paste a ticket above or choose a sample from the sidebar
        </div>
        <div style="font-size:0.82rem;margin-top:0.4rem">
            The agent will classify it, search the knowledge base, draft a response, and decide routing.
        </div>
    </div>
    """, unsafe_allow_html=True)
