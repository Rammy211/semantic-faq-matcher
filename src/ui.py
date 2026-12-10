import html
import time
from datetime import datetime

from src.config import HIGH_CONFIDENCE


def esc(value):
    return html.escape(str(value))


def brand_header(stats):
    return '''<div class="brand-header">
      <div class="brand-mark" aria-hidden="true">✦</div>
      <div class="brand-copy"><div class="brand-title">Semantic FAQ Matcher</div>
      <div class="brand-subtitle">Banking FAQ Intelligence</div></div>
    </div>'''


def live_status(stats):
    return (
        '<div class="live-status"><span class="live-dot"></span>'
        f'LIVE · {stats["n_faqs"]} FAQs indexed · {stats["n_train"]:,} queries'
        '</div>'
    )


def panel_heading(icon, title, compact=False):
    compact_class = " compact" if compact else ""
    return f'<div class="panel-heading{compact_class}"><span>{icon}</span><strong>{esc(title)}</strong></div>'


def empty_state(text):
    return f'<div class="empty-state">{esc(text)}</div>'


def metric_card(column, icon, value, label):
    column.markdown(
        f'<div class="metric-card"><div class="metric-icon">{icon}</div>'
        f'<div class="metric-copy"><div class="metric-value">{esc(value)}</div>'
        f'<div class="metric-label">{esc(label)}</div></div></div>',
        unsafe_allow_html=True,
    )


def confidence_levels(stats, threshold, high_threshold=HIGH_CONFIDENCE):
    """Count test-query confidence tiers using scores when available, histogram otherwise."""
    test_scores = stats.get("test_scores")
    if test_scores:
        high = sum(score >= high_threshold for score in test_scores)
        medium = sum(threshold <= score < high_threshold for score in test_scores)
        low = sum(score < threshold for score in test_scores)
        return {"high": high, "medium": medium, "low": low}

    hist = stats.get("hist", {})
    counts = hist.get("counts", [])
    lo = float(hist.get("lo", 0.0))
    hi = float(hist.get("hi", 1.0))
    if not counts or hi <= lo:
        return dict(stats.get("levels", {"high": 0, "medium": 0, "low": 0}))

    bin_width = (hi - lo) / len(counts)
    levels = {"high": 0, "medium": 0, "low": 0}
    for index, count in enumerate(counts):
        score = lo + (index + 0.5) * bin_width
        if score >= high_threshold:
            levels["high"] += int(count)
        elif score >= threshold:
            levels["medium"] += int(count)
        else:
            levels["low"] += int(count)
    return levels


def confidence_distribution(high, medium, low, total, high_threshold=0.80, match_threshold=0.55):
    total = max(total, 1)
    high_pct = high / total * 100
    medium_pct = medium / total * 100
    low_pct = low / total * 100
    high_label = f"High (≥{high_threshold:.2f})"
    medium_label = f"Medium ({match_threshold:.2f}–{high_threshold:.2f})"
    low_label = f"Low (&lt;{match_threshold:.2f})"
    return f'''<div class="chart-card distribution-card">
      <div class="chart-title">Confidence Distribution</div>
      <div class="distribution-body">
        <div class="donut" style="--high:{high_pct:.2f}%;--medium:{medium_pct:.2f}%">
          <div class="donut-center"><strong>Total</strong><span>{total:,}</span></div>
        </div>
        <div class="distribution-legend">
          <div><i class="legend-dot high"></i><span>{high_label}</span><b>{high_pct:.1f}%</b></div>
          <div><i class="legend-dot medium"></i><span>{medium_label}</span><b>{medium_pct:.1f}%</b></div>
          <div><i class="legend-dot low"></i><span>{low_label}</span><b>{low_pct:.1f}%</b></div>
        </div>
      </div>
    </div>'''


def test_performance_chart(stats, threshold=0.55):
    """Compare mean test-query similarity for the five highest-ranked FAQ intents."""
    rank_scores = stats.get("rank_score_percentages")
    if not rank_scores or len(rank_scores) < 5:
        return (
            '<div class="performance-card"><div class="chart-title">'
            'Test-Set Confidence Scores</div><div class="chart-subtitle">'
            'Ranked score data is missing. Run '
            '<code>python -m src.make_stats</code> and refresh the app.</div></div>'
        )

    rank_scores = [max(0.0, min(100.0, float(score))) for score in rank_scores[:5]]
    width, height = 640, 240
    left, right, top, bottom = 48, 626, 20, 198
    plot_height = bottom - top
    grid = []
    for tick in (0, 25, 50, 75, 100):
        y = bottom - plot_height * tick / 100
        grid.append(
            f'<line class="chart-grid" x1="{left}" x2="{right}" y1="{y:.1f}" y2="{y:.1f}"/>'
            f'<text class="chart-labels" x="{left - 8}" y="{y + 4:.1f}" text-anchor="end">{tick}%</text>'
        )

    slot_width = (right - left) / 5
    bar_width = slot_width * 0.52
    bars = []
    for index, score in enumerate(rank_scores):
        center_x = left + slot_width * (index + 0.5)
        bar_height = plot_height * score / 100
        bar_y = bottom - bar_height
        bars.append(
            f'<rect class="rank-bar rank-bar-{index + 1}" x="{center_x - bar_width / 2:.1f}" '
            f'y="{bar_y:.1f}" width="{bar_width:.1f}" height="{bar_height:.1f}" rx="5"/>'
            f'<text class="rank-value" x="{center_x:.1f}" y="{max(top + 12, bar_y - 6):.1f}" '
            f'text-anchor="middle">{score:.1f}%</text>'
            f'<text class="chart-labels rank-label" x="{center_x:.1f}" y="{bottom + 20}" '
            f'text-anchor="middle">Rank #{index + 1}</text>'
        )

    threshold_y = bottom - plot_height * max(0.0, min(100.0, threshold * 100)) / 100
    chart_svg = (
        f'<svg class="performance-svg" viewBox="0 0 {width} {height}" '
        'role="img" aria-label="Mean similarity percentage for FAQ ranks one through five">'
        + "".join(grid)
        + f'<line class="threshold-marker" x1="{left}" x2="{right}" y1="{threshold_y:.1f}" y2="{threshold_y:.1f}"/>'
        + f'<text class="threshold-marker-label" x="{right - 2}" y="{threshold_y - 4:.1f}" text-anchor="end">threshold {threshold:.2f}</text>'
        + "".join(bars)
        + "</svg>"
    )
    return (
        '<div class="performance-card">'
        '<div class="chart-title">Test-Set Confidence Scores</div>'
        f'<div class="chart-subtitle">Mean similarity for each FAQ rank across {stats["n_test"]:,} held-out queries</div>'
        f'{chart_svg}</div>'
    )


def recent_queries(history, threshold, limit=4):
    if not history:
        return '<div class="recent-empty">Search history will appear here after the first query.</div>'
    rows = []
    now = time.time()
    for item in history[:limit]:
        timestamp = item.get("time") or datetime.fromtimestamp(item["ts"]).strftime("%H:%M:%S")
        age_seconds = max(0, int(now - item["ts"]))
        relative_time = "just now" if age_seconds < 60 else f"{age_seconds // 60} min ago"
        confident = item["score"] >= threshold
        status_class = "status-matched" if confident else "status-review"
        status = "Matched ✓" if confident else "Review"
        rows.append(
            '<div class="recent-row">'
            f'<span title="{relative_time}">{esc(timestamp)}</span>'
            f'<span title="{esc(item["query"])}">{esc(item["query"])}</span>'
            f'<span title="{esc(item["question"])}">{esc(item["question"])}</span>'
            f'<span>{item["score"] * 100:.0f}%</span><span class="{status_class}">{status}</span>'
            '</div>'
        )
    return (
        '<div class="recent-table">'
        '<div class="recent-row recent-header"><span>TIME</span><span>QUERY</span><span>MATCH</span><span>CONFIDENCE</span><span>STATUS</span></div>'
        + "".join(rows)
        + "</div>"
    )


def answer_result(result, rank):
    score = result["score"]
    level = "high" if score >= HIGH_CONFIDENCE else "medium"
    return f'''<div class="faq-match {level}">
      <div class="faq-match-main">
        <div class="faq-match-title">{esc(result["question"])}</div>
        <div class="faq-match-meta">Confidence · {score * 100:.1f}%</div>
        <div class="confidence-track"><span style="width:{max(0, min(100, score * 100)):.1f}%"></span></div>
        <div class="faq-answer">{esc(result["answer"])}</div>
      </div>
      <div class="rank-badge">♛ <span>Rank #{rank}</span></div>
    </div>'''


def threshold_heading(title, description):
    return (
        '<div class="threshold-heading"><span class="threshold-icon">☷</span>'
        f'<strong>{esc(title)}</strong><span>{esc(description)}</span></div>'
    )


def threshold_caption(threshold):
    return (
        f'<div class="threshold-caption">Current threshold: {threshold:.2f} · Matches below this score are flagged for review.</div>'
    )
