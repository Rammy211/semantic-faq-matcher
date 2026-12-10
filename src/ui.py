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
    counts = stats["hist"]["counts"]
    lo = float(stats["hist"]["lo"])
    hi = float(stats["hist"]["hi"])
    width, height = 360, 170
    left, right, top, bottom = 34, 350, 16, 136
    maximum = max(counts, default=1)
    points = []
    for index, count in enumerate(counts):
        x = left + index * (right - left) / max(len(counts) - 1, 1)
        y = bottom - count / max(maximum, 1) * (bottom - top)
        points.append((x, y))
    line = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
    area = f"M {left},{bottom} L " + " L ".join(
        f"{x:.1f},{y:.1f}" for x, y in points
    ) + f" L {right},{bottom} Z"
    axis = "".join(
        f'<text x="{left + index * (right-left) / 3:.1f}" y="160" text-anchor="middle">{lo + index * (hi-lo) / 3:.1f}</text>'
        for index in range(4)
    )
    threshold_x = left + (max(lo, min(hi, threshold)) - lo) / max(hi - lo, 1e-9) * (right - left)
    return f'''<div class="performance-card">
      <div class="chart-title">Test-Set Confidence Scores</div>
      <div class="chart-subtitle">Distribution across {stats["n_test"]:,} held-out queries</div>
      <svg class="performance-svg" viewBox="0 0 {width} {height}" role="img" aria-label="Test set confidence score distribution">
        <defs><linearGradient id="scoreFill" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="var(--accent)" stop-opacity=".45"/><stop offset="1" stop-color="var(--accent)" stop-opacity=".02"/></linearGradient></defs>
        <line x1="{left}" y1="{top}" x2="{left}" y2="{bottom}" class="chart-axis"/>
        <line x1="{left}" y1="{bottom}" x2="{right}" y2="{bottom}" class="chart-axis"/>
        <path d="{area}" fill="url(#scoreFill)"/><polyline points="{line}" class="score-line"/>
        <line x1="{threshold_x:.1f}" y1="{top}" x2="{threshold_x:.1f}" y2="{bottom}" class="threshold-marker"/>
        <text x="{threshold_x + 4:.1f}" y="{top + 10}" class="threshold-marker-label">{threshold:.2f}</text>
        <g class="chart-labels">{axis}</g>
      </svg>
    </div>'''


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
