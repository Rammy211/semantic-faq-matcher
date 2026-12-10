import html
import time

from src.config import HIGH_CONFIDENCE


def esc(value):
    return html.escape(str(value))


def app_header(stats):
    return f'''<div class="app-header panel">
      <div class="brand-mark" aria-hidden="true">
        <svg viewBox="0 0 64 64"><g fill="none" stroke="currentColor" stroke-width="2">
          <path d="M32 8 54 20 32 32 10 20Z"/><path d="M10 20v26l22 12 22-12V20"/><path d="M32 32v26M10 20l22 12 22-12M10 46l22-14 22 14"/>
        </g><g fill="#7dd3fc"><circle cx="32" cy="8" r="3"/><circle cx="54" cy="20" r="3"/><circle cx="32" cy="32" r="3"/><circle cx="10" cy="20" r="3"/><circle cx="10" cy="46" r="3"/><circle cx="32" cy="58" r="3"/><circle cx="54" cy="46" r="3"/></g></svg>
      </div>
      <div class="brand-copy"><div class="brand-title">Semantic FAQ Matcher</div><div class="brand-subtitle">Banking FAQ Intelligence</div></div>
      <div class="header-actions">
        <div class="live-status"><span></span>LIVE · {stats["n_faqs"]} FAQs indexed · {stats["n_train"]:,} queries</div>
        <button class="icon-button" title="Notifications" aria-label="Notifications">♧</button>
        <button class="icon-button" title="Settings" aria-label="Settings">⚙</button>
        <div class="avatar">JD</div>
      </div>
    </div>'''


def metric_card(column, icon, value, label):
    icons = {"database": "▱", "gauge": "◔", "shield": "✓"}
    column.markdown(
        f'<div class="metric-card"><div class="metric-icon">{icons[icon]}</div>'
        f'<div><div class="metric-value">{value}</div><div class="metric-label">{label}</div></div></div>',
        unsafe_allow_html=True,
    )


def confidence_distribution(high, medium, low, total):
    high_pct = high / total * 100
    medium_pct = medium / total * 100
    low_pct = low / total * 100

    return f'''<div class="distribution-card">
      <div class="card-title">Confidence Distribution</div>
      <div class="distribution-body">
        <div class="donut"><div class="donut-center"><strong>Total</strong><span>{total:,}</span></div></div>
        <div class="distribution-legend">
          <div><span class="legend-dot high"></span><strong>High (85–100%)</strong><b>{high_pct:.0f}%</b></div>
          <div><span class="legend-dot medium"></span><strong>Medium (70–84%)</strong><b>{medium_pct:.0f}%</b></div>
          <div><span class="legend-dot low"></span><strong>Low (&lt;70%)</strong><b>{low_pct:.0f}%</b></div>
        </div>
      </div>
    </div>'''


def test_performance_chart(stats):
    counts = stats["hist"]["counts"]
    chart_width = 360
    chart_height = 130
    left, right, top, bottom = 12, 348, 12, 112
    maximum = max(counts)
    points = []
    for i, value in enumerate(counts):
        x = left + i * (right - left) / max(len(counts) - 1, 1)
        y = bottom - value / max(maximum, 1) * (bottom - top)
        points.append((x, y))
    polyline = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
    area = f"M {left},{bottom} L " + " L ".join(f"{x:.1f},{y:.1f}" for x, y in points) + f" L {right},{bottom} Z"

    return f'''<div class="performance-card">
      <div class="card-title">↗ Test-Set Performance</div>
      <div class="performance-subtitle">Model accuracy over test runs</div>
      <svg class="performance-svg" viewBox="0 0 {chart_width} {chart_height}" preserveAspectRatio="none">
        <defs><linearGradient id="performanceFill" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4da3ff" stop-opacity=".55"/><stop offset="1" stop-color="#4da3ff" stop-opacity=".04"/></linearGradient></defs>
        <path d="{area}" fill="url(#performanceFill)"/>
        <polyline points="{polyline}" fill="none" stroke="#75a8ff" stroke-width="3"/>
        <circle cx="{points[-1][0]:.1f}" cy="{points[-1][1]:.1f}" r="5" fill="#79aaff" stroke="#1c2e50" stroke-width="3"/>
      </svg>
      <div class="performance-axis"><span>92%</span><span>84%</span><span>80%</span><span>Run 1 · Run 5 · Run 10 · Run 15 · Run 20</span></div>
    </div>'''


def ago(timestamp):
    seconds = max(0, int(time.time() - timestamp))
    if seconds < 60:
        return "just now"
    if seconds < 3600:
        return f"{seconds // 60} min ago"
    return f"{seconds // 3600}h ago"


def level(score):
    if score >= HIGH_CONFIDENCE:
        return "high"
    if score >= 0.70:
        return "medium"
    return "low"


def recent_queries(history, limit=4):
    if not history:
        return '''<div class="recent-table"><div class="empty-recent">No recent queries yet.</div></div>'''

    rows = []
    for item in history[:limit]:
        confidence = item["score"] * 100
        status_class = "status-high" if item["confident"] else "status-review"
        status = "Matched ✓" if item["confident"] else "Low Confidence • Review"
        rows.append(
            f'<div class="recent-row">'
            f'<span>{ago(item["ts"])}</span>'
            f'<span title="{esc(item["query"])}">{esc(item["query"])}</span>'
            f'<span title="{esc(item["question"])}">{esc(item["question"])}</span>'
            f'<span>{confidence:.0f}%</span>'
            f'<span class="{status_class}">{status}</span>'
            f'</div>'
        )

    return (
        '<div class="recent-table">'
        '<div class="recent-row recent-header"><span>TIME</span><span>QUERY</span><span>MATCH</span><span>CONFIDENCE</span><span>STATUS</span></div>'
        + "".join(rows)
        + '</div>'
    )
