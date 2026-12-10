THEMES = {
    "Dark": {
        "bg": "#0a1020", "panel": "#111a2e", "panel2": "#0c1424", "border": "#263552",
        "text": "#e8edf8", "muted": "#8b97b3", "accent": "#6d8dff", "accent2": "#2dd4bf",
        "good": "#34d399", "warn": "#fbbf24", "glow": "rgba(109,141,255,.14)",
    },
    "Purple": {
        "bg": "#130a24", "panel": "#1d1235", "panel2": "#160d2a", "border": "#3b2b58",
        "text": "#f2ecff", "muted": "#a99bc9", "accent": "#a78bfa", "accent2": "#f472b6",
        "good": "#4ade80", "warn": "#fbbf24", "glow": "rgba(167,139,250,.16)",
    },
    "Brown": {
        "bg": "#17110c", "panel": "#241a13", "panel2": "#1c140e", "border": "#463525",
        "text": "#f6ece0", "muted": "#b39d88", "accent": "#d4a373", "accent2": "#e9c46a",
        "good": "#a3c76a", "warn": "#f4a261", "glow": "rgba(212,163,115,.14)",
    },
    "Light": {
        "bg": "#f2f5fb", "panel": "#ffffff", "panel2": "#f6f8fc", "border": "#d8dfeb",
        "text": "#18213a", "muted": "#64708a", "accent": "#4a67f0", "accent2": "#0d9488",
        "good": "#16a34a", "warn": "#d97706", "glow": "rgba(74,103,240,.10)",
    },
}

_CSS = r"""
:root{--bg:#0a1020;--panel:#111a2e;--panel2:#0c1424;--border:#263552;--text:#e8edf8;--muted:#8b97b3;--accent:#6d8dff;--accent2:#2dd4bf;--good:#34d399;--warn:#fbbf24;--glow:rgba(109,141,255,.14)}
*{box-sizing:border-box}
.stApp{background:var(--bg);color:var(--text);font-family:Inter,"Segoe UI",Arial,sans-serif}
[data-testid="stAppViewContainer"]{background:radial-gradient(ellipse at 10% 0%,color-mix(in srgb,var(--accent) 12%,var(--bg)),var(--bg) 58%)}
header[data-testid="stHeader"],#MainMenu,footer,[data-testid="stDecoration"]{display:none}
.block-container{max-width:1480px;padding:20px 28px 30px}
[data-testid="column"]{min-width:0}

.brand-header{min-height:84px;display:flex;align-items:center;gap:14px}
.brand-mark{width:54px;height:54px;display:flex;align-items:center;justify-content:center;color:var(--accent);font-size:42px;text-shadow:0 0 22px var(--glow)}
.brand-title{font-size:clamp(24px,2.4vw,36px);font-weight:820;letter-spacing:-1px;line-height:1.04}
.brand-subtitle{font-size:16px;color:var(--accent);margin-top:5px}
.live-status{padding:10px 14px;border:1px solid var(--border);border-radius:999px;background:var(--panel);font-weight:700;font-size:13px;text-align:center;white-space:nowrap}
.live-dot{display:inline-block;width:9px;height:9px;border-radius:50%;background:var(--good);margin-right:8px;box-shadow:0 0 9px var(--good)}
[data-testid="stRadio"]>label{display:none}
[data-testid="stRadio"] [role="radiogroup"]{justify-content:flex-end;gap:8px;flex-wrap:wrap}
[data-testid="stRadio"] [role="radiogroup"] label{font-size:12px!important;color:var(--text)!important}
[data-testid="stRadio"] [role="radiogroup"] label p{font-size:12px!important}

[data-testid="st-key-search_panel"],[data-testid="st-key-answers_panel"],[data-testid="st-key-analytics_panel"],[data-testid="st-key-threshold_panel"]{background:var(--panel);border:1px solid var(--border);border-radius:16px;padding:16px 18px;margin-bottom:16px;box-shadow:0 10px 30px rgba(0,0,0,.12)}
.panel-heading{display:flex;align-items:center;gap:9px;font-size:20px;margin:0 0 12px;color:var(--text)}
.panel-heading>span{color:var(--accent);font-size:22px}.panel-heading.compact{font-size:17px;margin:16px 0 8px}
[data-testid="st-key-search_panel"] [data-testid="stForm"]{border:0;padding:0}
[data-testid="st-key-search_panel"] [data-testid="stTextInput"]{margin:0}
.stTextInput>div>div>input{min-height:48px!important;border:1px solid var(--border)!important;border-radius:10px!important;background:var(--panel2)!important;color:var(--text)!important;padding:0 14px!important}
.stTextInput input::placeholder{color:var(--muted)!important}
[data-testid="stFormSubmitButton"]>button{height:42px;border:1px solid var(--accent)!important;border-radius:10px!important;background:var(--accent)!important;color:#fff!important;font-weight:750!important}
[data-testid="stFormSubmitButton"]>button p{color:#fff!important}
.example-label{color:var(--muted);font-size:13px;margin:12px 0 7px}
.stButton>button,.stDownloadButton>button{border:1px solid var(--border)!important;border-radius:10px!important;background:var(--panel2)!important;color:var(--text)!important;font-weight:650!important;min-height:40px}
.stButton>button:hover,.stDownloadButton>button:hover{border-color:var(--accent)!important;color:var(--accent)!important}
.stButton>button p,.stDownloadButton>button p{color:inherit!important}

.faq-match{position:relative;margin:10px 0;padding:14px 108px 13px 15px;border:1px solid var(--border);border-radius:12px;background:var(--panel2)}
.faq-match.high{box-shadow:inset 3px 0 var(--good)}.faq-match.medium{box-shadow:inset 3px 0 var(--accent)}
.faq-match-title{font-size:16px;font-weight:780;line-height:1.3;color:var(--text)}
.faq-match-meta{font-size:12px;color:var(--muted);margin:7px 0 4px}
.confidence-track{height:5px;border-radius:9px;background:var(--border);overflow:hidden}.confidence-track span{height:100%;display:block;border-radius:9px;background:linear-gradient(90deg,var(--accent),var(--accent2))}
.faq-answer{font-size:13px;line-height:1.5;color:var(--text);margin-top:9px}
.rank-badge{position:absolute;right:11px;top:11px;padding:7px 9px;border:1px solid var(--border);border-radius:9px;background:var(--glow);font-size:13px;font-weight:750;white-space:nowrap}.rank-badge span{font-size:12px}
.empty-state,.recent-empty{padding:28px 14px;text-align:center;color:var(--muted)}
[data-testid="st-key-answers_panel"] [data-testid="stButton"] button{background:var(--glow)!important;border-color:var(--accent)!important}

.metric-card{height:92px;border:1px solid var(--border);border-radius:12px;background:var(--panel2);display:flex;align-items:center;justify-content:center;gap:12px;padding:10px}
.metric-icon{width:38px;height:38px;display:flex;align-items:center;justify-content:center;border-radius:10px;background:var(--glow);color:var(--accent);font-size:21px}
.metric-value{font-size:clamp(22px,2.4vw,34px);font-weight:850;line-height:1.05;text-align:center}.metric-label{font-size:12px;color:var(--muted);margin-top:5px;text-align:center}
.chart-card{height:240px;margin-top:14px;border:1px solid var(--border);border-radius:12px;background:var(--panel2);padding:13px}
.chart-title{font-size:15px;font-weight:780}.chart-subtitle{font-size:11px;color:var(--muted);margin-top:2px}
.distribution-body{height:190px;display:flex;align-items:center;justify-content:space-around;gap:10px}
.donut{width:142px;height:142px;flex:0 0 142px;border-radius:50%;display:flex;align-items:center;justify-content:center;background:conic-gradient(var(--good) 0 var(--high),var(--accent) var(--high) calc(var(--high) + var(--medium)),var(--muted) calc(var(--high) + var(--medium)) 100%);position:relative}
.donut:before{content:"";position:absolute;width:96px;height:96px;border-radius:50%;background:var(--panel2)}
.donut-center{position:relative;z-index:1;display:flex;flex-direction:column;text-align:center}.donut-center strong{font-size:12px}.donut-center span{font-size:19px;font-weight:850}
.distribution-legend{min-width:0;flex:1}.distribution-legend div{display:grid;grid-template-columns:9px 1fr auto;align-items:center;gap:6px;margin:11px 0;font-size:11px}.distribution-legend b{font-size:12px}.legend-dot{width:8px;height:8px;border-radius:50%}.legend-dot.high{background:var(--good)}.legend-dot.medium{background:var(--accent)}.legend-dot.low{background:var(--muted)}
.performance-svg{width:100%;height:174px;margin-top:8px;overflow:visible}.chart-axis{stroke:var(--border);stroke-width:1}.score-line{fill:none;stroke:var(--accent);stroke-width:2.5}.chart-labels{fill:var(--muted);font-size:10px}

.recent-table{border:1px solid var(--border);border-radius:10px;overflow:hidden}.recent-row{min-height:42px;display:grid;grid-template-columns:.75fr 1.2fr 1.35fr .65fr .8fr;align-items:center;border-top:1px solid var(--border);font-size:11px}.recent-row>*{padding:0 7px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.recent-header{min-height:34px;border-top:0;background:var(--glow);color:var(--muted);font-weight:800}.status-matched{color:var(--good);font-weight:750}.status-review{color:var(--warn);font-weight:750}

.threshold-heading{display:flex;align-items:center;gap:11px;flex-wrap:wrap}.threshold-heading strong{font-size:18px}.threshold-heading>span:last-child{font-size:13px;color:var(--muted)}.threshold-icon{font-size:22px;color:var(--accent)}
[data-testid="st-key-threshold_panel"] [data-testid="stSlider"]{padding:2px 6px 0}.stSlider [role="slider"]{background:var(--accent)!important;border-color:var(--accent)!important}.stSlider [data-baseweb="slider"] div[role="progressbar"]{background:var(--accent)!important}
.threshold-caption{text-align:center;color:var(--muted);font-size:12px;margin:0 0 3px}

@media(max-width:900px){.block-container{padding:14px}.live-status{font-size:11px;white-space:normal}.metric-card{height:82px}.chart-card{height:auto;min-height:220px}.distribution-body{height:180px}.brand-title{font-size:25px}.brand-mark{width:38px;height:38px;font-size:32px}}
@media(max-width:600px){.recent-row{grid-template-columns:.7fr 1.2fr 1fr .6fr}.recent-row>*:nth-child(5){display:none}.brand-subtitle{font-size:13px}.live-status{padding:7px;font-size:10px}}
"""


def build_css(name="Dark"):
    theme = THEMES.get(name, THEMES["Dark"])
    variables = ";".join(f"--{key}:{value}" for key, value in theme.items())
    return f"<style>:root{{{variables}}}{_CSS}</style>"
