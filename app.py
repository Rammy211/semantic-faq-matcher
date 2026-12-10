import json
import time
from datetime import datetime

import pandas as pd
import streamlit as st

from src import ui
from src.categories import category_of
from src.config import ARTIFACTS_DIR, CONFIDENCE_THRESHOLD, MODEL_NAME
from src.matcher import FAQMatcher
from src.theme import THEMES, build_css

st.set_page_config(page_title="Semantic FAQ Matcher", layout="wide")

EXAMPLES = [
    ("Card not arrived", "my card hasnt shown up yet"),
    ("Charged twice", "why did I get charged twice"),
    ("Off-topic", "what's the weather in Paris"),
]


@st.cache_resource
def load_matcher():
    m = FAQMatcher()
    m.match("warm up")  # load the model once so timings are fair
    return m


@st.cache_data
def load_stats():
    path = ARTIFACTS_DIR / "dashboard_stats.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


matcher = load_matcher()
stats = load_stats()
ss = st.session_state
ss.setdefault("theme", "Dark")
ss.setdefault("history", [])
ss.setdefault("last", None)
ss.setdefault("show_faq", False)
ss.setdefault("saved_msg", "")


# ---------- Callbacks (run before the page redraws) ----------
def run_match(query):
    query = (query or "").strip()
    if not query:
        return
    t0 = time.perf_counter()
    results = matcher.match(query, top_k=3)
    ms = (time.perf_counter() - t0) * 1000
    best = results[0]
    entry = {
        "ts": time.time(),
        "time": datetime.now().strftime("%H:%M:%S"),
        "query": query,
        "intent": best["intent"],
        "question": best["question"],
        "answer": best["answer"],
        "score": best["score"],
        "ms": round(ms, 1),
        "confident": matcher.is_confident(results),
        "category": category_of(best["intent"]),
    }
    ss.history.append(entry)
    ss.last = {**entry, "results": results}
    ss.show_faq = False
    ss.saved_msg = ""


def submit_form():
    run_match(ss.q_input)


def toggle_faq():
    ss.show_faq = not ss.show_faq


def add_to_training():
    if not ss.last:
        return
    path = ARTIFACTS_DIR / "added_queries.csv"
    row = pd.DataFrame([{"text": ss.last["query"], "category": ss.last["intent"]}])
    row.to_csv(path, mode="a", header=not path.exists(), index=False)
    ss.saved_msg = "Saved to artifacts/added_queries.csv"

def reset_session():
    ss.history = []
    ss.last = None
    ss.show_faq = False
    ss.saved_msg = ""
    ss.q_input = ""

# ---------- Page ----------
st.markdown(build_css(ss.theme), unsafe_allow_html=True)

if stats is None:
    st.error("Run `python -m src.make_stats` first, then refresh this page.")
    st.stop()

# Header + theme switcher
c1, c2 = st.columns([3, 2])
with c1:
    st.markdown(
        '<div class="app-title">Banking Semantic FAQ Matcher</div>'
        '<div class="app-sub">FAQ matching · Real-time semantic search</div>',
        unsafe_allow_html=True)
with c2:
    with st.container(key="themebox"):
        st.radio("Theme", list(THEMES), key="theme", horizontal=True,
                 label_visibility="collapsed")

# KPI cards
hist = ss.history
n = len(hist)
matched = sum(h["confident"] for h in hist)
avg_conf = sum(h["score"] for h in hist) / n if n else None
avg_ms = sum(h["ms"] for h in hist) / n if n else None

k = st.columns(4)
k[0].markdown(ui.kpi("📄", "Total FAQs", f'{stats["n_faqs"]}',
                     f'{stats["n_train"]:,} example queries indexed'), unsafe_allow_html=True)
k[1].markdown(ui.kpi("🎯", "Matched Queries", f"{matched}",
                     f"{matched / n * 100:.1f}% match rate · this session" if n else "Run a query to start",
                     "good" if n else ""), unsafe_allow_html=True)
k[2].markdown(ui.kpi("📊", "Avg. Confidence", f"{avg_conf * 100:.1f}%" if n else "—",
                     f'Test-set average {stats["mean_score"] * 100:.1f}%', "good"),
              unsafe_allow_html=True)
k[3].markdown(ui.kpi("⏱️", "Avg. Response Time", f"{avg_ms:.0f} ms" if n else "—",
                     "Per Query"), unsafe_allow_html=True)

st.write("")
left, right = st.columns([1.55, 1], gap="medium")

# ---------- Left column ----------
with left:
    with st.container(key="panel_perf"):
        st.markdown(ui.perf_header(
            f'Top-1 similarity score on {stats["n_test"]:,} test queries · dots = your queries'),
            unsafe_allow_html=True)
        h = stats["hist"]
        marks = [(x["score"], ui.level(x["score"])) for x in hist]
        st.markdown(ui.area_chart(h["lo"], h["hi"], h["counts"], CONFIDENCE_THRESHOLD, marks),
                    unsafe_allow_html=True)
        st.markdown(ui.level_stats(stats["levels"], stats["n_test"]), unsafe_allow_html=True)
        st.markdown(ui.session_stats(hist), unsafe_allow_html=True)    

    with st.container(key="panel_top"):
        a, b, c = st.columns([2.4, 1, 1])
        a.markdown(ui.title("Top Matched FAQs", "Your most recent queries in this session"),
                   unsafe_allow_html=True)
        csv = (pd.DataFrame(hist).drop(columns=["ts", "answer"]).to_csv(index=False)
               if hist else "")
        b.download_button("Export CSV", csv, "session_matches.csv", "text/csv",
                          disabled=not hist, use_container_width=True)
        c.button("↻ Reset", key="reset_btn", on_click=reset_session,
                 disabled=not hist, use_container_width=True)
        st.markdown(ui.match_rows(hist), unsafe_allow_html=True)

# ---------- Right column ----------
with right:
    with st.container(key="panel_search"):
        st.markdown(ui.title("Search & Test"), unsafe_allow_html=True)
        with st.form("search_form"):
            f1, f2 = st.columns([3, 1.4])
            f1.text_input("Query", key="q_input", label_visibility="collapsed",
                          placeholder="Enter a user question to test matching...")
            f2.form_submit_button("Run Match →", on_click=submit_form, use_container_width=True)

        ex = st.columns(3)
        for col, (label, q) in zip(ex, EXAMPLES):
            col.button(label, key=f"ex_{label}", on_click=run_match, args=(q,),
                       use_container_width=True)

        st.markdown(ui.result_card(ss.last), unsafe_allow_html=True)

        st.markdown(ui.title("Suggested Actions", small=True), unsafe_allow_html=True)
        b1, b2 = st.columns(2)
        b1.button("View FAQ", on_click=toggle_faq, disabled=ss.last is None,
                  use_container_width=True)
        b2.button("Add to Training Set", on_click=add_to_training, disabled=ss.last is None,
                  use_container_width=True)
        if ss.saved_msg:
            st.caption(ss.saved_msg)
        if ss.show_faq and ss.last:
            st.markdown(ui.answer_card(ss.last), unsafe_allow_html=True)

    with st.container(key="panel_answers"):
        st.markdown(ui.title("Answers", "Answers for the top 3 matched FAQ questions"),
                    unsafe_allow_html=True)
        if ss.last and ss.last["results"]:
            for rank, result in enumerate(ss.last["results"], start=1):
                st.markdown(
                    '<div class="result">'
                    f'<div class="muted">Match {rank} · {result["score"]:.3f} similarity</div>'
                    f'<div class="row-q" style="margin-top:.35rem">{ui.esc(result["question"])}</div>'
                    f'<div class="answer">{ui.esc(result["answer"])}</div>'
                    '</div>',
                    unsafe_allow_html=True,
                )
        else:
            st.markdown(
                '<div class="empty">Run a match to see answers for the top 3 FAQ matches.</div>',
                unsafe_allow_html=True,
            )

with right:
    with st.container(key="panel_model"):
        built = datetime.fromtimestamp((ARTIFACTS_DIR / "faq.index").stat().st_mtime)
        st.markdown(ui.model_info(stats, MODEL_NAME, built.strftime("%b %d, %Y %H:%M")),
                    unsafe_allow_html=True)
