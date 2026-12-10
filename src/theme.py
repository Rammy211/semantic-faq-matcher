THEMES = None

_CSS = r"""
:root{
  --bg:#071d3b;
  --panel:#10284b;
  --panel2:#18365f;
  --text:#f7faff;
  --muted:#bdccdf;
  --accent:#58a4ff;
  --good:#63d8a7;
  --warn:#f4bd60;
}
*{box-sizing:border-box}
.stApp{background:#071d3b;color:var(--text);font-family:Inter,"Segoe UI",Arial,sans-serif}
header[data-testid="stHeader"],#MainMenu,footer,[data-testid="stDecoration"]{display:none}
.block-container{max-width:1320px;padding:10px 0 24px}
[data-testid="stAppViewContainer"]{background:linear-gradient(135deg,#081f40 0%,#09274d 55%,#091b39 100%)}

.panel{background:rgba(20,49,86,.72);border:1px solid rgba(154,191,239,.42);border-radius:12px;box-shadow:0 10px 28px rgba(1,10,28,.16)}
.app-header{height:86px;margin-bottom:18px;padding:18px 24px;display:flex;align-items:center;border-radius:10px}
.brand-mark{width:62px;height:62px;margin-right:10px;color:#91a6ff}.brand-mark svg{width:100%;height:100%}
.brand-copy{line-height:1}.brand-title{font-size:38px;font-weight:820;letter-spacing:-1.5px}.brand-subtitle{font-size:19px;color:#81afff;margin-top:7px}
.header-actions{margin-left:auto;display:flex;align-items:center;gap:10px}.live-status{height:38px;padding:0 13px;border:1px solid rgba(137,176,225,.16);border-radius:7px;background:rgba(31,67,112,.55);display:flex;align-items:center;font-size:14px;font-weight:700}
.live-status span{width:8px;height:8px;border-radius:50%;background:#63dba8;margin-right:8px;box-shadow:0 0 10px #63dba8}.icon-button{width:40px;height:40px;border:0;border-radius:8px;color:#b9cae2;background:transparent;font-size:21px}.avatar{width:42px;height:42px;border-radius:50%;display:flex;align-items:center;justify-content:center;background:linear-gradient(135deg,#6478ec,#5551be);font-weight:800}

.dashboard-grid{width:100}[data-testid="column"]{min-width:0}
.search-card{padding:11px 12px 10px;margin-bottom:12px;height:178px}.search-card [data-testid="stForm"]{border:0;padding:0}.search-card [data-testid="stTextInput"]{width:100%;margin:0}
.stTextInput>div>div>input{height:48px!important;border:1px solid rgba(155,188,232,.28)!important;border-radius:8px!important;background:rgba(20,52,92,.8)!important;color:white!important;padding:0 14px!important}.stTextInput input::placeholder{color:#8299b8}
.search-card [data-testid="stFormSubmitButton"]>button{height:36px;margin-top:8px;border:1px solid rgba(142,181,235,.38)!important;border-radius:8px!important;background:rgba(66,92,145,.22)!important;color:#dfeaff!important;font-weight:700}
.example-label{color:#9ab0cd;font-size:12px;margin:8px 0 5px}.search-card [data-testid="stButton"] button{height:50px!important;border:1px solid rgba(142,181,235,.38)!important;border-radius:8px!important;background:rgba(66,92,145,.22)!important;color:#dfeaff!important;font-size:12px;font-weight:700}

.matched-card{padding:13px 14px;height:412px;overflow:auto}.section-title{height:36px;font-size:20px;font-weight:800;display:flex;align-items:center;gap:8px}.section-title>span{color:#9fb1ff}
.faq-match{position:relative;min-height:112px;margin:7px 0;padding:12px 90px 10px 14px;border:1px solid rgba(157,190,234,.34);border-radius:9px;background:rgba(31,68,112,.7)}.faq-match-main{min-width:0}.faq-match-title{font-size:16px;font-weight:800;color:#f7faff;line-height:1.15}.faq-match-meta{font-size:11px;color:#d9e7f7;margin-top:5px}.faq-answer{font-size:11px;line-height:1.45;color:#dce7f6;margin-top:9px}.rank-badge{position:absolute;right:10px;top:10px;width:82px;height:30px;border:1px solid rgba(160,191,232,.35);border-radius:8px;background:rgba(103,133,180,.28);display:flex;align-items:center;justify-content:center;font-size:16px}.rank-badge span{font-size:11px;margin-left:5px;font-weight:800}.matched-card [data-testid="stButton"] button{height:34px;border-radius:8px;border:1px solid rgba(158,193,237,.45);background:rgba(38,77,121,.8);color:#eef5ff}.empty-state{height:280px;display:flex;align-items:center;justify-content:center;color:#9bb0ca;font-size:14px}

.analytics-card{padding:13px 12px 11px;height:602px}.bar-icon{color:#89aaff}.metric-card{height:74px;border:1px solid rgba(160,190,232,.34);border-radius:8px;background:rgba(35,72,117,.62);display:flex;align-items:center;justify-content:center;gap:12px}.metric-icon{width:28px;height:38px;border:1px solid rgba(112,170,231,.4);border-radius:6px;display:flex;align-items:center;justify-content:center;font-size:19px;color:#78b7ff}.metric-value{font-size:30px;font-weight:850;line-height:1}.metric-label{font-size:11px;color:#b9c9de;text-align:center;margin-top:6px}

.distribution-card,.performance-card{height:170px;margin-top:10px;border:1px solid rgba(150,185,226,.28);border-radius:9px;padding:10px 12px;background:rgba(15,44,82,.28)}.card-title{font-size:14px;font-weight:800}.distribution-body{height:130px;display:flex;align-items:center}.donut{width:118px;height:118px;border-radius:50%;background:conic-gradient(#6f68df 0 60%,#52a8bd 60 88%,#9e79d0 88% 100%);display:flex;align-items:center;justify-content:center}.donut:before{content:"";position:absolute;width:82px;height:82px;border-radius:50%;background:#18365f}.donut-center{position:relative;z-index:2;text-align:center;display:flex;flex-direction:column}.donut-center strong{font-size:11px}.donut-center span{font-size:15px;font-weight:800}.distribution-legend{margin-left:10px;flex:1}.distribution-legend div{height:27px;display:grid;grid-template-columns:10px 1fr 30px;align-items:center;font-size:10px}.distribution-legend strong{font-weight:600}.distribution-legend b{text-align:right}.legend-dot{width:7px;height:7px;border-radius:50%}.legend-dot.high{background:#70a2ff}.legend-dot.medium{background:#67c2bf}.legend-dot.low{background:#9e79d0}
.performance-subtitle{font-size:10px;color:#adbed2;text-align:center}.performance-svg{width:100%;height:112px}.performance-axis{position:relative;height:12px;color:#91a5be;font-size:9px}.performance-axis span:nth-child(1){position:absolute;left:2px;top:-96px}.performance-axis span:nth-child(2){position:absolute;left:2px;top:-58px}.performance-axis span:nth-child(3){position:absolute;left:2px;top:-20px}.performance-axis span:nth-child(4){position:absolute;right:4px;bottom:-2px}

.recent-heading{font-size:16px;font-weight:800;margin:12px 0 7px}.recent-heading span{margin-right:7px}.recent-table{border:1px solid rgba(148,183,225,.25);border-radius:8px;overflow:hidden}.recent-row{min-height:38px;display:grid;grid-template-columns:.75fr 1.25fr 1.35fr .65fr .9fr;align-items:center;border-top:1px solid rgba(148,183,225,.16);font-size:10px}.recent-row>*{padding:0 7px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.recent-header{height:34px;border-top:0;color:#bfcee0;font-weight:800}.status-high,.status-review{font-weight:800}.status-high{color:#70dfad}.status-review{color:#f4bd60}.empty-recent{height:70px;display:flex;align-items:center;justify-content:center;color:#9bb0ca}

.threshold-card{height:98px;margin-top:12px;padding:10px 14px}.threshold-heading{display:flex;align-items:center;gap:10px;font-size:13px}.threshold-heading strong{font-size:15px}.threshold-heading>span:last-child{font-size:12px;color:#c2cee0}.threshold-icon{font-size:20px}.threshold-card [data-testid="stSlider"]{padding:0 30px}.threshold-card [role="slider"]{width:20px!important;height:20px!important;background:#7aa8ff!important;border:3px solid #5a83d8!important}.threshold-scale{position:relative;height:18px;margin-top:-23px;padding:0 30px;display:flex;justify-content:space-between;color:#91a4be;font-size:12px}.threshold-current{position:absolute;left:55%;top:-27px;transform:translateX(-50%);height:24px;padding:4px 10px;border-radius:12px;background:#6f83dc;color:white;font-weight:800}.threshold-caption{text-align:center;color:#aabbd0;font-size:11px;margin-top:4px}

@media(max-width:1000px){.block-container{padding:8px}.brand-title{font-size:26px}.brand-subtitle{font-size:14px}.app-header{height:auto}.live-status{display:none}.analytics-card,.matched-card{height:auto}.threshold-card{height:auto}}
"""


def build_css():
    if not isinstance(_CSS, str):
        return "<style></style>"
    return "<style>" + _CSS + "</style>"
