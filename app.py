import json
import time
from datetime import datetime

import streamlit as st

from src import ui
from src.categories import category_of
from src.config import ARTIFACTS_DIR, CONFIDENCE_THRESHOLD
from src.matcher import FAQMatcher
from src.theme import build_css

st.set_page_config(
    page_title="Semantic FAQ Matcher",
    layout="wide",
    initial_sidebar_state="collapsed",
)

EXAMPLES = [
    ("Overdraft fees", "What are overdraft fees?"),
    ("Transfer dispute", "How do I dispute a transaction?"),
    ("Daily limit", "What is the daily transfer limit?"),
    ("Card frozen", "How do I freeze my card?"),
]


@st.cache_resource
def load_matcher():
    matcher = FAQMatcher()
    matcher.match("warm up")
    return matcher


@st.cache_data
def load_stats():
    path = ARTIFACTS_DIR / "dashboard_stats.json"
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


matcher = load_matcher()
stats = load_stats()
ss = st.session_state
ss.setdefault("history", [])
ss.setdefault("last", None)
ss.setdefault("show_more_answers", False)
ss.setdefault("threshold", CONFIDENCE_THRESHOLD)


def run_match(query):
    query = (query or "").strip()
    if not query:
        return

    started = time.perf_counter()
    results = matcher.match(query, top_k=len(matcher.faq))
    elapsed_ms = (time.perf_counter() - started) * 1000
    ss.show_more_answers = False

    if not results:
        ss.last = None
        return

    best = results[0]
    entry = {
        "ts": time.time(),
        "time": datetime.now().strftime("%H:%M:%S"),
        "query": query,
        "intent": best["intent"],
        "question": best["question"],
        "answer": best["answer"],
        "score": best["score"],
        "ms": round(elapsed_ms, 1),
        "confident": best["score"] >= ss.threshold,
        "category": category_of(best["intent"]),
    }
    ss.history.insert(0, entry)
    ss.history = ss.history[:20]
    ss.last = {**entry, "results": results}


def show_more_answers():
    ss.show_more_answers = True


def reset_session():
    ss.history = []
    ss.last = None
    ss.show_more_answers = False


try:
    st.markdown(build_css(), unsafe_allow_html=True)
except Exception:
    # Keep the app usable if CSS injection encounters a rendering issue.
    st.markdown("<style></style>", unsafe_allow_html=True)

if stats is None:
    st.error("Run `python -m src.make_stats` first, then refresh this page.")
    st.stop()

st.markdown(ui.app_header(stats), unsafe_allow_html=True)
st.markdown('<div class="dashboard-grid">', unsafe_allow_html=True)

left, right = st.columns([1.36, 1], gap="medium")

with left:
    st.markdown('<div class="search-card panel">', unsafe_allow_html=True)

    with st.form("banking_search", clear_on_submit=False):
        query = st.text_input(
            "Ask a banking question",
            key="search_query",
            placeholder="Ask a banking question...",
            label_visibility="collapsed",
        )
        submitted = st.form_submit_button("Search", use_container_width=True)
        if submitted:
            run_match(query)

    st.markdown('<div class="example-label">Example questions:</div>', unsafe_allow_html=True)
    example_cols = st.columns(4)
    for col, (label, example_query) in zip(example_cols, EXAMPLES):
        col.button(
            label,
            key=f"example_{label}",
            on_click=run_match,
            args=(example_query,),
            use_container_width=True,
        )

    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="matched-card panel">', unsafe_allow_html=True)
    st.markdown('<div class="section-title"><span>✦</span> Top 3 Matched FAQs</div>', unsafe_allow_html=True)

    if ss.last:
        visible = ss.last["results"] if ss.show_more_answers else ss.last["results"][:3]
        for rank, result in enumerate(visible, 1):
            confidence_class = "matched-high" if result["score"] >= 0.80 else "matched-medium"
            st.markdown(
                f'<div class="faq-match {confidence_class}">'
                f'<div class="faq-match-main"><div class="faq-match-title">{ui.esc(result["question"])} </div>'
                f'<div class="faq-match-meta">Confidence · {result["score"] * 100:.0f}%</div>'
                f'<div class="faq-answer">{ui.esc(result["answer"])} </div></div>'
                f'<div class="rank-badge">♛<span>Rank #{rank}</span></div></div>',
                unsafe_allow_html=True,
            )
        if len(ss.last["results"]) > 3 and not ss.show_more_answers:
            st.button("View More..", key="view_more", on_click=show_more_answers, use_container_width=True)
    else:
        st.markdown('<div class="empty-state">Ask a question to see matched answers.</div>', unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)

with right:
    st.markdown('<div class="analytics-card panel">', unsafe_allow_html=True)
    st.markdown('<div class="section-title"><span class="bar-icon">▥</span> Analytics</div>', unsafe_allow_html=True)

    history_count = len(ss.history)
    matched_count = sum(item["confident"] for item in ss.history)
    avg_confidence = (
        sum(item["score"] for item in ss.history) / history_count
        if history_count
        else stats["mean_score"]
    )

    metric_cols = st.columns(3)
    ui.metric_card(metric_cols[0], "database", f'{stats["n_test"]:,}', "Test Queries")
    ui.metric_card(metric_cols[1], "gauge", f"{avg_confidence * 100:.1f}%", "Avg Confidence")
    ui.metric_card(
        metric_cols[2],
        "shield",
        f"{(matched_count / history_count * 100 if history_count else stats['levels']['high'] / stats['n_test'] * 100):.1f}%",
        "Matched Queries",
    )

    analytics_cols = st.columns([1, 1.25])
    with analytics_cols[0]:
        st.markdown(
            ui.confidence_distribution(
                stats["levels"]["high"],
                stats["levels"]["medium"],
                stats["levels"]["low"],
                max(stats["n_test"], 1),
            ),
            unsafe_allow_html=True,
        )
    with analytics_cols[1]:
        st.markdown(ui.test_performance_chart(stats), unsafe_allow_html=True)

    st.markdown('<div class="recent-heading"><span>◷</span> Recent Queries</div>', unsafe_allow_html=True)
    st.markdown(ui.recent_queries(ss.history), unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

st.markdown('</div>', unsafe_allow_html=True)

st.markdown('<div class="threshold-card panel">', unsafe_allow_html=True)
st.markdown(
    '<div class="threshold-heading"><span class="threshold-icon">≛</span><strong>Threshold Control</strong>'
    '<span>Adjust confidence threshold for match acceptance. Higher threshold = fewer but higher-confidence matches.</span></div>',
    unsafe_allow_html=True,
)
threshold = st.slider(
    "Confidence threshold",
    0.0,
    1.0,
    float(ss.threshold),
    0.01,
    label_visibility="collapsed",
)
if threshold != ss.threshold:
    ss.threshold = threshold
    for item in ss.history:
        item["confident"] = item["score"] >= threshold

st.markdown(
    f'<div class="threshold-scale"><span>0.0</span><span class="threshold-current">{ss.threshold:.2f}</span><span>1.0</span></div>',
    unsafe_allow_html=True,
)
st.markdown(
    f'<div class="threshold-caption">Current threshold: {ss.threshold:.2f} • Matches below this are flagged for review or escalation to support agent.</div>',
    unsafe_allow_html=True,
)
st.markdown('</div>', unsafe_allow_html=True)
