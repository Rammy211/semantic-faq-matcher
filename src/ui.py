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
    """Render the test-score histogram as the original filled area chart."""
    hist = stats.get("hist", {})
    counts = hist.get("counts", [])
    lo = float(hist.get("lo", 0.0))
    hi = float(hist.get("hi", 1.0))
    if not counts or hi <= lo:
        return (
            '<div class="performance-card"><div class="chart-title">'
            'Test-Set Confidence Scores</div><div class="chart-subtitle">'
            'No score distribution is available. Run '
            '<code>python -m src.make_stats</code> to generate it.</div></div>'
        )

    width, height = 640, 240
    left, right, top, bottom = 46, 626, 16, 202
    maximum = max(max(counts), 1)
    y_max = maximum * 1.12

    def x_for(score):
        return left + (right - left) * (score - lo) / (hi - lo)

    def y_for(count):
        return top + (bottom - top) * (1 - count / y_max)

    bin_width = (hi - lo) / len(counts)
    points = [
        (x_for(lo + (index + 0.5) * bin_width), y_for(count))
        for index, count in enumerate(counts)
    ]
    line = " L".join(f"{x:.1f},{y:.1f}" for x, y in points)
    area = (
        f"M{points[0][0]:.1f},{y_for(0):.1f} L{line} "
        f"L{points[-1][0]:.1f},{y_for(0):.1f} Z"
    )

    grid = []
    for tick in range(5):
        value = y_max * tick / 4
        y = y_for(value)
        grid.append(
            f'<line class="chart-grid" x1="{left}" x2="{right}" y1="{y:.1f}" y2="{y:.1f}"/>'
            f'<text class="chart-labels" x="{left - 8}" y="{y + 4:.1f}" text-anchor="end">{round(value)}</text>'
        )

    x_ticks = []
    tick_step = 0.1
    first_tick = int(lo / tick_step) + 1
    last_tick = int(hi / tick_step)
    for tick in range(first_tick, last_tick + 1):
        score = tick * tick_step
        x_ticks.append(
            f'<text class="chart-labels" x="{x_for(score):.1f}" y="{height - 10}" text-anchor="middle">{score:.1f}</text>'
        )

    dots = "".join(
        f'<circle class="score-point" cx="{x:.1f}" cy="{y:.1f}" r="2.5"/>'
        for x, y in points
    )
    marker_score = min(max(float(threshold), lo), hi)
    marker_x = x_for(marker_score)
    marker_label_x = min(max(marker_x + 6, left + 4), right - 70)
    chart_svg = (
        f'<svg class="performance-svg" viewBox="0 0 {width} {height}" '
        'role="img" aria-label="Histogram of test-set confidence scores">'
        '<defs><linearGradient id="scoreFill" x1="0" x2="0" y1="0" y2="1">'
        '<stop offset="0" style="stop-color:var(--accent);stop-opacity:.5"/>'
        '<stop offset="1" style="stop-color:var(--accent);stop-opacity:.02"/>'
        '</linearGradient></defs>'
        + "".join(grid)
        + f'<path d="{area}" fill="url(#scoreFill)"/>'
        + f'<path class="score-line" d="M{line}"/>'
        + dots
        + f'<line class="threshold-marker" x1="{marker_x:.1f}" x2="{marker_x:.1f}" y1="{top}" y2="{bottom}"/>'
        + f'<text class="threshold-marker-label" x="{marker_label_x:.1f}" y="{top + 11}">threshold {threshold:.2f}</text>'
        + "".join(x_ticks)
        + "</svg>"
    )
    return (
        '<div class="performance-card">'
        '<div class="chart-title">Test-Set Confidence Scores</div>'
        f'<div class="chart-subtitle">Distribution across {stats["n_test"]:,} held-out queries</div>'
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
