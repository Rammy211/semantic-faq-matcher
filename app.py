import json
import time
from datetime import datetime

import pandas as pd
import streamlit as st

from src import ui
from src.categories import category_of
from src.config import ARTIFACTS_DIR, CONFIDENCE_THRESHOLD, HIGH_CONFIDENCE
from src.matcher import FAQMatcher
from src.theme import THEMES, build_css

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
INITIAL_ANSWER_COUNT = 3


@st.cache_resource
def load_matcher():
    instance = FAQMatcher()
    instance.match("warm up")
    return instance


@st.cache_data
def load_stats():
    path = ARTIFACTS_DIR / "dashboard_stats.json"
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


matcher = load_matcher()
stats = load_stats()
ss = st.session_state
ss.setdefault("theme", "Dark")
ss.setdefault("history", [])
ss.setdefault("last", None)
ss.setdefault("show_more_answers", False)
ss.setdefault("threshold", CONFIDENCE_THRESHOLD)
ss.setdefault("search_query", "")
ss.setdefault("threshold_control", float(ss.threshold))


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
    timestamp = time.time()
    entry = {
        "ts": timestamp,
        "time": datetime.fromtimestamp(timestamp).strftime("%H:%M:%S"),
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
    ss.search_query = ""


def update_threshold():
    ss.threshold = float(ss.threshold_control)
    for item in ss.history:
        item["confident"] = item["score"] >= ss.threshold
    if ss.last:
        ss.last["confident"] = ss.last["score"] >= ss.threshold


if stats is None:
    st.error("Run `python -m src.make_stats` first, then refresh this page.")
    st.stop()

header_left, header_right = st.columns([3.2, 2.8], vertical_alignment="center")
with header_left:
    st.markdown(ui.brand_header(stats), unsafe_allow_html=True)
with header_right:
    status_col, theme_col = st.columns([1.5, 1.7], vertical_alignment="center")
    with status_col:
        st.markdown(ui.live_status(stats), unsafe_allow_html=True)
    with theme_col:
        st.radio(
            "Theme",
            list(THEMES),
            key="theme",
            horizontal=True,
            label_visibility="collapsed",
        )

st.markdown(build_css(ss.theme), unsafe_allow_html=True)
st.write("")

left, right = st.columns([1.08, 1], gap="medium")

with left:
    with st.container(key="search_panel"):
        st.markdown(ui.panel_heading("⌕", "Ask a banking question"), unsafe_allow_html=True)
        with st.form("banking_search", clear_on_submit=False, border=False):
            query = st.text_input(
                "Ask a banking question",
                key="search_query",
                placeholder="Ask a banking question...",
                label_visibility="collapsed",
            )
            submitted = st.form_submit_button("Search  →", use_container_width=True)
        if submitted:
            run_match(query)

        st.markdown('<div class="example-label">Example questions</div>', unsafe_allow_html=True)
        example_cols = st.columns(4)
        for col, (label, example_query) in zip(example_cols, EXAMPLES):
            col.button(
                label,
                key=f"example_{label}",
                on_click=run_match,
                args=(example_query,),
                use_container_width=True,
            )

    with st.container(key="answers_panel"):
        st.markdown(ui.panel_heading("✦", "Top Matched FAQs"), unsafe_allow_html=True)
        if ss.last:
            results = ss.last["results"]
            visible = results if ss.show_more_answers else results[:INITIAL_ANSWER_COUNT]
            for rank, result in enumerate(visible, start=1):
                st.markdown(ui.answer_result(result, rank), unsafe_allow_html=True)
            if len(results) > INITIAL_ANSWER_COUNT and not ss.show_more_answers:
                st.button(
                    "View More..",
                    key="view_more_answers",
                    on_click=show_more_answers,
                    use_container_width=True,
                )
        else:
            st.markdown(
                ui.empty_state("Ask a banking question to see the closest FAQ answers."),
                unsafe_allow_html=True,
            )

with right:
    history = ss.history
    history_count = len(history)
    matched_count = sum(item["confident"] for item in history)
    avg_confidence = (
        sum(item["score"] for item in history) / history_count
        if history_count
        else stats["mean_score"]
    )
    match_rate = (
        matched_count / history_count
        if history_count
        else stats["levels"]["high"] / max(stats["n_test"], 1)
    )

    with st.container(key="analytics_panel"):
        st.markdown(ui.panel_heading("▥", "Analytics"), unsafe_allow_html=True)
        metric_cols = st.columns(3)
        ui.metric_card(metric_cols[0], "▤", f'{stats["n_test"]:,}', "Test Queries")
        ui.metric_card(metric_cols[1], "◴", f"{avg_confidence * 100:.1f}%", "Avg Confidence")
        ui.metric_card(metric_cols[2], "✓", f"{match_rate * 100:.1f}%", "Matched Queries")

        chart_cols = st.columns([1, 1.25], gap="small")
        levels = ui.confidence_levels(stats, ss.threshold, HIGH_CONFIDENCE)
        with chart_cols[0]:
            st.markdown(
                ui.confidence_distribution(
                    levels["high"],
                    levels["medium"],
                    levels["low"],
                    max(stats["n_test"], 1),
                    high_threshold=HIGH_CONFIDENCE,
                    match_threshold=ss.threshold,
                ),
                unsafe_allow_html=True,
            )
        with chart_cols[1]:
            with st.container(key="confidence_panel"):
                st.markdown(
                    ui.test_performance_chart(stats, threshold=ss.threshold),
                    unsafe_allow_html=True,
                )
                st.slider(
                    "Confidence threshold",
                    0.0,
                    1.0,
                    float(ss.threshold),
                    0.01,
                    label_visibility="collapsed",
                    key="threshold_control",
                    on_change=update_threshold,
                )
                st.markdown(ui.threshold_caption(ss.threshold), unsafe_allow_html=True)

        st.markdown(ui.panel_heading("◷", "Recent Queries", compact=True), unsafe_allow_html=True)
        st.markdown(ui.recent_queries(history, ss.threshold), unsafe_allow_html=True)
        action_cols = st.columns([1, 1, 2])
        session_csv = (
            pd.DataFrame(history).drop(columns=["ts"], errors="ignore").to_csv(index=False)
            if history else ""
        )
        action_cols[0].download_button(
            "Export CSV",
            session_csv,
            "session_matches.csv",
            "text/csv",
            disabled=not history,
            use_container_width=True,
        )
        action_cols[1].button(
            "Reset session",
            key="reset_session_button",
            on_click=reset_session,
            disabled=not history,
            use_container_width=True,
        )
