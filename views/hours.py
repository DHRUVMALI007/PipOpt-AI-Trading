import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import warnings
warnings.filterwarnings("ignore", category=RuntimeWarning)
# ═══════════════════════════════════════════════════════════════════════════
#  PLOTLY THEME
# ═══════════════════════════════════════════════════════════════════════════
PLOTLY_LAYOUT = dict(
    template="plotly_dark",
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="Space Mono, monospace", color="#6b7fa8", size=11),
    margin=dict(l=10, r=10, t=10, b=10),
    xaxis=dict(gridcolor="#1c2740", zerolinecolor="#1c2740", showgrid=True),
    yaxis=dict(gridcolor="#1c2740", zerolinecolor="#1c2740", showgrid=True),
    hovermode="x unified",
    hoverlabel=dict(bgcolor="#0d1320", bordercolor="#1c2740", font_color="#e8edf8"),
)
_LEGEND = dict(bgcolor="rgba(0,0,0,0)", bordercolor="#1c2740")

# ═══════════════════════════════════════════════════════════════════════════
#  CSS
# ═══════════════════════════════════════════════════════════════════════════
HOURS_CSS = """
<style>
.metric-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 1.1rem 1.25rem;
    box-shadow: 0 0 0 1px var(--border), 0 8px 32px rgba(0,0,0,.5);
    position: relative; overflow: hidden; height: 100%;
}
.metric-card::before {
    content: ''; position: absolute;
    top: 0; left: 0; right: 0; height: 2px;
}
.metric-card.accent::before  { background: var(--accent); }
.metric-card.green::before   { background: var(--green); }
.metric-card.red::before     { background: var(--red); }
.metric-card.yellow::before  { background: var(--yellow); }
.metric-card.purple::before  { background: var(--purple); }
.metric-card.teal::before    { background: #00bcd4; }
.metric-card.orange::before  { background: #ff9100; }

.metric-label {
    font-size: .68rem; font-family: 'Space Mono', monospace;
    letter-spacing: .11em; text-transform: uppercase;
    color: var(--sub); margin-bottom: .55rem;
}
.metric-value { font-size: 1.9rem; font-weight: 800; line-height: 1; color: var(--text); }
.metric-sub   { font-size: .72rem; font-family: 'Space Mono', monospace; color: var(--sub); margin-top: .35rem; }
.metric-badge {
    display: inline-block; font-size: .62rem;
    font-family: 'Space Mono', monospace;
    padding: .14rem .45rem; border-radius: 4px; margin-top: .45rem;
}
.badge-green  { background: rgba(0,230,118,.15);  color: var(--green); }
.badge-red    { background: rgba(255,23,68,.15);   color: var(--red); }
.badge-blue   { background: rgba(0,229,255,.1);    color: var(--accent); }
.badge-orange { background: rgba(255,145,0,.15);   color: #ff9100; }
.badge-teal   { background: rgba(0,188,212,.15);   color: #00bcd4; }
.badge-yellow { background: rgba(255,214,0,.15);   color: var(--yellow); }

.chart-wrap {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: .9rem .95rem .75rem .95rem;
    box-shadow: 0 0 0 1px var(--border), 0 8px 32px rgba(0,0,0,.5);
    margin-bottom: .45rem;
}
.chart-title {
    font-size: .72rem; font-weight: 700;
    letter-spacing: .04em; color: var(--text); margin-bottom: .55rem;
}

.dash-section {
    font-size: .66rem; font-family: 'Space Mono', monospace;
    letter-spacing: .13em; text-transform: uppercase;
    color: var(--sub); margin: 1.55rem 0 .65rem;
    padding-bottom: .42rem; border-bottom: 1px solid var(--border);
}

/* ── PARAM PANEL ── */
.param-panel {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 1.4rem 1.5rem 1.1rem;
    box-shadow: 0 8px 32px rgba(0,0,0,.4);
    position: relative; overflow: hidden; margin-bottom: 1rem;
}
.param-panel::before {
    content: ''; position: absolute;
    top: 0; left: 0; right: 0; height: 2px;
    background: linear-gradient(90deg, #ff9100, var(--yellow));
}
.param-title {
    font-size: .72rem; font-family: 'Space Mono', monospace;
    letter-spacing: .12em; text-transform: uppercase;
    color: var(--sub); margin-bottom: 1.1rem;
}

/* ── SLIDER ── */
[data-testid="stSlider"] > div > div > div > div { background: #ff9100 !important; }
[data-testid="stSlider"] label {
    font-family: 'Space Mono', monospace !important;
    font-size: .72rem !important; color: var(--sub) !important;
    letter-spacing: .06em !important;
}

/* ── RUN BUTTON ── */
.run-btn-wrap .stButton > button {
    background: rgba(255,145,0,.1) !important;
    border: 1px solid #ff9100 !important;
    color: #ff9100 !important;
    font-family: 'Space Mono', monospace !important;
    font-size: .78rem !important; letter-spacing: .12em !important;
    border-radius: 8px !important; padding: .7rem 2rem !important;
    transition: all .2s !important; width: 100% !important;
}
.run-btn-wrap .stButton > button:hover {
    background: rgba(255,145,0,.2) !important;
    box-shadow: 0 0 22px rgba(255,145,0,.25) !important;
}

/* ── NAV BUTTONS ── */
.stButton > button {
    background: transparent !important;
    border: 1px solid var(--border) !important;
    color: var(--sub) !important;
    font-family: 'Space Mono', monospace !important;
    font-size: .72rem !important; letter-spacing: .08em !important;
    border-radius: 8px !important; padding: .55rem 1rem !important;
    transition: all .2s !important; width: 100% !important;
}
.stButton > button:hover {
    border-color: var(--accent) !important;
    color: var(--accent) !important;
    background: rgba(0,229,255,.06) !important;
}

/* ── RESULT BANNERS ── */
.result-banner {
    display: flex; align-items: center; gap: .75rem;
    padding: .75rem 1.2rem;
    background: rgba(0,230,118,.05);
    border: 1px solid rgba(0,230,118,.2);
    border-radius: 10px;
    font-family: 'Space Mono', monospace;
    font-size: .74rem; color: var(--green); margin-bottom: 1rem;
}
.result-banner.warn {
    background: rgba(255,214,0,.04);
    border-color: rgba(255,214,0,.2); color: var(--yellow);
}
.result-banner.info {
    background: rgba(255,145,0,.05);
    border-color: rgba(255,145,0,.2); color: #ff9100;
}
.result-banner.err {
    background: rgba(255,23,68,.05);
    border-color: rgba(255,23,68,.2); color: var(--red);
}

/* ── HOUR PILLS ── */
.hour-grid {
    display: flex; flex-wrap: wrap; gap: .6rem;
    padding: .75rem 0 1rem;
}
.hour-pill {
    display: flex; flex-direction: column; align-items: center;
    background: rgba(255,145,0,.08);
    border: 1px solid rgba(255,145,0,.35);
    border-radius: 10px; padding: .55rem .9rem;
    font-family: 'Space Mono', monospace;
    min-width: 80px;
}
.hour-pill-time { font-size: .8rem; font-weight: 700; color: #ff9100; }
.hour-pill-label { font-size: .6rem; color: var(--sub); letter-spacing: .07em; margin-top: .2rem; }

/* ── 24H CLOCK GRID ── */
.clock-grid {
    display: grid; grid-template-columns: repeat(12, 1fr);
    gap: 4px; padding: .5rem 0;
}
.clock-cell {
    height: 36px; border-radius: 5px;
    display: flex; align-items: center; justify-content: center;
    font-family: 'Space Mono', monospace; font-size: .6rem;
    font-weight: 700; transition: all .2s; cursor: default;
}
.clock-cell.active {
    background: rgba(255,145,0,.2);
    border: 1px solid rgba(255,145,0,.5);
    color: #ff9100;
}
.clock-cell.inactive {
    background: rgba(28,39,64,.4);
    border: 1px solid var(--border);
    color: var(--muted);
}

/* ── STAT TABLE ── */
.stat-row {
    display: flex; justify-content: space-between; gap: .75rem;
    padding: .42rem 0; border-bottom: 1px solid var(--border);
    font-family: 'Space Mono', monospace; font-size: .74rem;
}
.stat-row:last-child { border-bottom: none; }
.stat-key { color: var(--sub); }
.stat-val { color: var(--text); font-weight: 700; }
.stat-val.green { color: var(--green); }
.stat-val.red   { color: var(--red); }

/* ── VALIDATION CARD ── */
.val-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 10px; padding: 1rem 1.2rem;
    font-family: 'Space Mono', monospace; font-size: .72rem;
    color: var(--sub); line-height: 1.8;
    margin-bottom: .45rem;
}
.val-row { display: flex; align-items: center; gap: .65rem; padding: .3rem 0; }
.val-row span { color: var(--text); }

/* ── INSIGHT CARD ── */
.insight-card {
    background: linear-gradient(135deg, #0d1a2d 0%, #0a1225 100%);
    border: 1px solid var(--border);
    border-left: 3px solid #ff9100;
    border-radius: 12px; padding: 1.25rem 1.35rem;
    font-family: 'Space Mono', monospace;
    font-size: .74rem; line-height: 1.85; color: var(--text);
}
.insight-row {
    display: flex; align-items: flex-start;
    gap: .65rem; margin-bottom: .45rem;
    padding-bottom: .45rem;
    border-bottom: 1px solid rgba(28,39,64,.55);
}
.insight-row:last-child { border-bottom: none; margin-bottom: 0; }
.insight-icon { font-size: 1rem; flex-shrink: 0; margin-top: .05rem; }
.insight-text { color: var(--sub); font-size: .72rem; }
.insight-text strong { color: var(--text); display: block; margin-bottom: .08rem; }

/* ── WAITING SCREEN ── */
.wait-screen {
    display: flex; flex-direction: column;
    align-items: center; justify-content: center;
    padding: 4rem 2rem 5rem; text-align: center;
}
.clock-loader {
    position: relative; width: 72px; height: 72px;
    border-radius: 50%;
    border: 2px solid var(--border);
    margin-bottom: 2rem;
}
.clock-loader::before {
    content: '';
    position: absolute; top: 50%; left: 50%;
    width: 2px; height: 28px;
    background: #ff9100;
    transform-origin: bottom center;
    transform: translateX(-50%) translateY(-100%);
    animation: tick 2s linear infinite;
}
.clock-loader::after {
    content: '';
    position: absolute; top: 50%; left: 50%;
    width: 2px; height: 20px;
    background: var(--yellow);
    transform-origin: bottom center;
    transform: translateX(-50%) translateY(-100%) rotate(90deg);
    animation: tick 24s linear infinite;
}
@keyframes tick { 0% { transform: translateX(-50%) translateY(-100%) rotate(0deg); } 100% { transform: translateX(-50%) translateY(-100%) rotate(360deg); } }
.wait-title {
    font-family: 'Space Mono', monospace; font-size: 1rem;
    font-weight: 700; color: var(--text); letter-spacing: .06em; margin-bottom: .6rem;
}
.wait-sub {
    font-family: 'Space Mono', monospace; font-size: .72rem;
    color: var(--sub); letter-spacing: .06em; line-height: 2; max-width: 480px;
}
.wait-sub b { color: #ff9100; }
.wait-dots { display: flex; gap: 10px; margin-top: 2rem; }
.wait-dots span {
    width: 8px; height: 8px; border-radius: 50%;
    background: #ff9100; animation: dot-bounce .9s ease-in-out infinite;
}
.wait-dots span:nth-child(2) { animation-delay:.15s; }
.wait-dots span:nth-child(3) { animation-delay:.3s; }
@keyframes dot-bounce {
    0%,100% { transform:translateY(0);    opacity:.4; }
    50%      { transform:translateY(-8px); opacity:1; }
}

/* ── DOWNLOAD ── */
[data-testid="stDownloadButton"] > button {
    background: rgba(255,145,0,.1) !important;
    border: 1px solid rgba(255,145,0,.4) !important;
    color: #ff9100 !important;
    font-family: 'Space Mono', monospace !important;
    font-size: .72rem !important; letter-spacing: .08em !important;
    border-radius: 8px !important; padding: .55rem 1.2rem !important;
    width: 100% !important; transition: all .2s !important;
}
[data-testid="stDownloadButton"] > button:hover {
    background: rgba(255,145,0,.2) !important;
}

[data-testid="stMetric"] { display: none; }
</style>
"""


# ═══════════════════════════════════════════════════════════════════════════
#  HELPERS
# ═══════════════════════════════════════════════════════════════════════════
def _card(color, label, value, sub="", badge="", badge_type="blue"):
    badge_html = f'<div class="metric-badge badge-{badge_type}">{badge}</div>' if badge else ""
    return (
        f'<div class="metric-card {color}">'
        f'<div class="metric-label">{label}</div>'
        f'<div class="metric-value">{value}</div>'
        f'<div class="metric-sub">{sub}</div>'
        f'{badge_html}</div>'
    )

def _section(title):
    st.markdown(f'<div class="dash-section">{title}</div>', unsafe_allow_html=True)

def _safe(v, default=0.0):
    try:
        f = float(v)
        return default if pd.isna(f) else f
    except Exception:
        return default

def _badge(val, hi, lo, hi_lbl, mid_lbl, lo_lbl):
    if val >= hi: return hi_lbl, "green"
    if val >= lo: return mid_lbl, "blue"
    return lo_lbl, "red"


# ═══════════════════════════════════════════════════════════════════════════
#  CHARTS
# ═══════════════════════════════════════════════════════════════════════════
def _equity_chart(trades, balance_series):
    peak     = balance_series.cummax()
    drawdown = balance_series - peak

    fig = make_subplots(rows=2, cols=1, shared_xaxes=True,
                        row_heights=[0.72, 0.28], vertical_spacing=0.05)
    fig.add_trace(go.Scatter(
        x=trades.index, y=balance_series, mode="lines", name="Balance",
        line=dict(color="#ff9100", width=2),
        fill="tozeroy", fillcolor="rgba(255,145,0,.06)",
    ), row=1, col=1)
    fig.add_trace(go.Scatter(
        x=trades.index, y=peak, mode="lines", name="Peak",
        line=dict(color="#ffd600", width=1, dash="dot"),
    ), row=1, col=1)
    fig.add_trace(go.Bar(
        x=trades.index, y=drawdown, name="Drawdown",
        marker_color="rgba(255,23,68,.5)",
    ), row=2, col=1)
    fig.update_layout(**PLOTLY_LAYOUT, height=380,
                      legend=dict(**_LEGEND, orientation="h", y=1.04, x=0))
    fig.update_yaxes(tickprefix="$", row=1, col=1,
                     gridcolor="#1c2740", zerolinecolor="#1c2740")
    fig.update_yaxes(tickprefix="$", row=2, col=1,
                     gridcolor="#1c2740", zerolinecolor="#1c2740")
    return fig


def _hour_bar_chart(trades, best_hours):
    """P&L grouped by hour of day — shows which hours are profitable."""
    tmp = trades.copy()
    if "profit" not in tmp.columns:
        return None
    try:
        if not isinstance(tmp.index, pd.DatetimeIndex):
            tmp.index = pd.to_datetime(tmp.index)
        tmp["hour"] = tmp.index.hour
        by_hour = tmp.groupby("hour")["profit"].agg(["sum", "count", "mean"]).reset_index()
        by_hour.columns = ["hour", "total_pnl", "trades", "avg_pnl"]

        colors = []
        for h in by_hour["hour"]:
            if h in best_hours:
                colors.append("#ff9100")
            elif by_hour.loc[by_hour["hour"] == h, "total_pnl"].values[0] >= 0:
                colors.append("rgba(0,230,118,.55)")
            else:
                colors.append("rgba(255,23,68,.55)")

        fig = go.Figure()
        fig.add_hline(y=0, line_color="#2a3a5a", line_width=1)
        fig.add_trace(go.Bar(
            x=[f"{h:02d}:00" for h in by_hour["hour"]],
            y=by_hour["total_pnl"],
            marker_color=colors,
            marker_line_width=0,
            customdata=by_hour[["trades", "avg_pnl"]].values,
            hovertemplate=(
                "<b>%{x}</b><br>"
                "Total P&L: $%{y:,.2f}<br>"
                "Trades: %{customdata[0]}<br>"
                "Avg P&L: $%{customdata[1]:.2f}<extra></extra>"
            ),
            name="P&L by Hour",
        ))

        # highlight selected hours with a shape overlay
        for h in best_hours:
            fig.add_vrect(
                x0=f"{h:02d}:00", x1=f"{h:02d}:00",
                fillcolor="rgba(255,145,0,.06)",
                line_width=0, layer="below",
            )

        fig.update_layout(**PLOTLY_LAYOUT, height=300, showlegend=False)
        fig.update_xaxes(tickangle=-45, tickfont=dict(size=9))
        fig.update_yaxes(tickprefix="$")
        return fig
    except Exception:
        return None


def _win_rate_by_hour(trades, best_hours):
    """Win rate % per hour as a polar/radial bar chart."""
    tmp = trades.copy()
    if "profit" not in tmp.columns:
        return None
    try:
        if not isinstance(tmp.index, pd.DatetimeIndex):
            tmp.index = pd.to_datetime(tmp.index)
        tmp["hour"] = tmp.index.hour
        tmp["win"]  = (tmp["profit"] > 0).astype(int)

        by_hour = tmp.groupby("hour")["win"].agg(["mean", "count"]).reset_index()
        by_hour.columns = ["hour", "win_rate", "count"]
        by_hour["win_rate_pct"] = by_hour["win_rate"] * 100

        colors = [
            "#ff9100" if h in best_hours else
            ("#00e676" if wr >= 50 else "#ff1744")
            for h, wr in zip(by_hour["hour"], by_hour["win_rate_pct"])
        ]

        fig = go.Figure(go.Barpolar(
            r=by_hour["win_rate_pct"],
            theta=[f"{h:02d}:00" for h in by_hour["hour"]],
            width=[360 / 24] * len(by_hour),
            marker_color=colors,
            marker_line_width=0,
            opacity=0.85,
            hovertemplate="<b>%{theta}</b><br>Win Rate: %{r:.1f}%<extra></extra>",
        ))
        fig.update_layout(
            **{k: v for k, v in PLOTLY_LAYOUT.items() if k not in ("xaxis", "yaxis", "hovermode")},
            height=300,
            polar=dict(
                bgcolor="rgba(0,0,0,0)",
                radialaxis=dict(
                    visible=True, range=[0, 100],
                    ticksuffix="%", tickfont=dict(size=8, color="#6b7fa8"),
                    gridcolor="#1c2740", linecolor="#1c2740",
                ),
                angularaxis=dict(
                    tickfont=dict(size=8, color="#6b7fa8"),
                    gridcolor="#1c2740", linecolor="#1c2740",
                    direction="clockwise",
                ),
            ),
            showlegend=False,
        )
        return fig
    except Exception:
        return None


def _pnl_scatter(trades, profit_series):
    y_vals = profit_series.tolist()
    colors = ["#ff9100" if v > 0 else "#ff1744" for v in y_vals]
    fig = go.Figure()
    fig.add_hline(y=0, line_color="#2a3a5a", line_width=1)
    fig.add_trace(go.Scatter(
        x=list(range(len(trades))), y=y_vals, mode="markers",
        marker=dict(color=colors, size=5, opacity=0.75),
        hovertemplate="Trade #%{x}<br>P&L: $%{y:.2f}<extra></extra>",
    ))
    fig.update_layout(**PLOTLY_LAYOUT, height=280, showlegend=False)
    fig.update_yaxes(tickprefix="$")
    return fig


def _cumulative_pnl(trades, profit_series):
    cum = profit_series.cumsum()
    fig = go.Figure()
    fig.add_hline(y=0, line_color="#2a3a5a", line_width=1)
    fig.add_trace(go.Scatter(
        x=list(range(len(trades))), y=cum,
        mode="lines", name="Cum P&L",
        line=dict(color="#ff9100", width=2),
        fill="tozeroy", fillcolor="rgba(255,145,0,.07)",
    ))
    fig.update_layout(**PLOTLY_LAYOUT, height=280, showlegend=False)
    fig.update_yaxes(tickprefix="$")
    return fig


def _clock_html(best_hours):
    """24-hour visual clock grid showing selected vs non-selected hours."""
    cells = ""
    for h in range(24):
        cls = "active" if h in best_hours else "inactive"
        cells += f'<div class="clock-cell {cls}">{h:02d}</div>'
    return f'<div class="clock-grid">{cells}</div>'


# ═══════════════════════════════════════════════════════════════════════════
#  MAIN
# ═══════════════════════════════════════════════════════════════════════════
def show_hours():
    st.markdown(HOURS_CSS, unsafe_allow_html=True)

    # ── Guard ───────────────────────────────────────────────────────────────
    signals = st.session_state.get("signals") or st.session_state.get("signals_df")
    prices  = st.session_state.get("prices")  or st.session_state.get("prices_df")

    if signals is None or prices is None:
        st.markdown(
            '<div class="result-banner warn">⚠ &nbsp; No data found — please upload CSV files first.</div>',
            unsafe_allow_html=True,
        )
        return

    # ══════════════════════════════════════════════════════════════════════
    # PARAMETER PANEL
    # ══════════════════════════════════════════════════════════════════════
    _section("⚙️ Optimization Settings")

    st.markdown(
        '<div class="param-panel"><div class="param-title">Trading Hours Configuration</div>',
        unsafe_allow_html=True,
    )

    pc1, pc2, pc3, pc4 = st.columns([2, 2, 2, 1])

    with pc1:
        num_hours = st.slider(
            "Number of Trading Hours", min_value=1, max_value=10, value=5,
            help="How many hours per day the GA will select as best trading windows",
        )
    with pc2:
        gens = st.slider(
            "Generations", min_value=1, max_value=30, value=10,
            help="GA generations — more = better result, slower",
        )
    with pc3:
        pop = st.slider(
            "Population Size", min_value=10, max_value=60, value=20,
            help="Candidate solutions per generation",
        )
    with pc4:
        complexity = gens * pop
        c_lbl  = "FAST"   if complexity < 200 else ("MED" if complexity < 400 else "HEAVY")
        c_type = "green"  if complexity < 200 else ("blue" if complexity < 400 else "orange")
        st.markdown(
            _card("orange", "Complexity", f"{complexity}",
                  f"{gens}g × {pop}p", c_lbl, c_type),
            unsafe_allow_html=True,
        )

    # SL / TP row
    st.markdown("<div style='height:.5rem'></div>", unsafe_allow_html=True)
    sl_default = float(st.session_state.get("sl", 5.0))
    tp_default = float(st.session_state.get("tp", 10.0))

    sc1, sc2, sc3 = st.columns([2, 2, 4])
    with sc1:
        sl = st.slider("Stop Loss (USD)", min_value=0.5, max_value=20.0,
                       value=sl_default, step=0.5)
    with sc2:
        tp = st.slider("Take Profit (USD)", min_value=1.0, max_value=30.0,
                       value=tp_default, step=0.5)
    with sc3:
        rr = tp / sl if sl > 0 else 0
        rr_lbl  = "OPTIMAL" if rr >= 2 else ("FAIR" if rr >= 1.5 else "LOW")
        rr_type = "green"   if rr >= 2 else ("blue" if rr >= 1.5 else "red")
        st.markdown(
            _card("yellow", "R:R Ratio", f"{rr:.1f}x",
                  f"SL ${sl:.1f}  ·  TP ${tp:.1f}", rr_lbl, rr_type),
            unsafe_allow_html=True,
        )

    st.markdown("</div>", unsafe_allow_html=True)

    # ── Run button ──────────────────────────────────────────────────────────
    st.markdown('<div class="run-btn-wrap">', unsafe_allow_html=True)
    run_clicked = st.button("⏰  FIND BEST TRADING HOURS", key="hours_run")
    st.markdown('</div>', unsafe_allow_html=True)

    if run_clicked:
        with st.spinner("Running Hours Optimisation…"):
            try:
                from PipOpt import PipOpt

                pipopt = PipOpt(signals, prices)
                best_hours, score = pipopt.run_hours_optimizer(
                    optimizer_type="ga",
                    sl_value=sl,
                    tp_value=tp,
                    optimize_metric="ProfitFactor",
                    num_hours=num_hours,
                    gens=gens,
                    pop_size=pop,
                )

                # backtest with best hours
                pipopt2 = PipOpt(
                    signals, prices,
                    stoploss_usd=sl,
                    takeprofit_usd=tp,
                    trading_hours=best_hours,
                )
                h_trades, h_metrics = pipopt2.run_backtest()

                st.session_state.update({
                    "hours_metrics": h_metrics,
                    "hours_trades":  h_trades,
                    "hours_best":    best_hours,
                    "hours_score":   score,
                    "hours_sl":      sl,
                    "hours_tp":      tp,
                })

            except Exception as e:
                st.error(f"Hours optimisation failed: {e}")
                return

    # ── check results ───────────────────────────────────────────────────────
    h_metrics   = st.session_state.get("hours_metrics")
    h_trades    = st.session_state.get("hours_trades")
    best_hours  = st.session_state.get("hours_best", [])

    if h_metrics is None or h_trades is None or not isinstance(h_trades, pd.DataFrame) or h_trades.empty:
        # ── Animated waiting screen ──────────────────────────────────────
        st.markdown(f"""
        <div class="wait-screen">
            <div class="clock-loader"></div>
            <div class="wait-title">Hours Optimiser Ready</div>
            <div class="wait-sub">
                The GA will test every combination of <b>{num_hours} trading hours</b>
                out of 24 possible windows.<br>
                It will keep the combination that maximises
                <b>Profit Factor</b> using SL <b>${sl:.1f}</b> / TP <b>${tp:.1f}</b>.<br>
                Hit the button above to start.
            </div>
            <div class="wait-dots"><span></span><span></span><span></span></div>
        </div>
        """, unsafe_allow_html=True)
        return

    # ── pull metrics ─────────────────────────────────────────────────────────
    sl_used = _safe(st.session_state.get("hours_sl", sl))
    tp_used = _safe(st.session_state.get("hours_tp", tp))
    score   = _safe(st.session_state.get("hours_score", 0))

    pf  = _safe(h_metrics.get("ProfitFactor",       0))
    wr  = _safe(h_metrics.get("WinRate",             0)) * 100
    dd  = _safe(h_metrics.get("MaxDrawDown",         0))
    bal = _safe(h_metrics.get("FinalBalance",        0))
    sr  = _safe(h_metrics.get("SharpeRatio",         0))
    so  = _safe(h_metrics.get("SortinoRatio",        0))
    tot = int(_safe(h_metrics.get("TotalTrades",     len(h_trades))))
    mw  = int(_safe(h_metrics.get("MaxRepeatedWin",  0)))
    ml  = int(_safe(h_metrics.get("MaxRepeatedLoss", 0)))
    lwr = _safe(h_metrics.get("LongTradesWinRate",   0)) * 100
    swr = _safe(h_metrics.get("ShortTradesWinRate",  0)) * 100

    profit_series = (
        pd.to_numeric(h_trades["profit"], errors="coerce").fillna(0)
        if "profit" in h_trades.columns
        else pd.Series([0.0] * len(h_trades), index=h_trades.index)
    )
    balance_series = (
        pd.to_numeric(h_trades["account_balance"], errors="coerce").ffill().fillna(0)
        if "account_balance" in h_trades.columns
        else None
    )
    avg_p = _safe(profit_series.mean())
    max_p = _safe(profit_series.max())
    min_p = _safe(profit_series.min())

    # ── success banner ──────────────────────────────────────────────────────
    hours_str = "  ·  ".join(f"{h:02d}:00" for h in sorted(best_hours))
    st.markdown(
        f'<div class="result-banner">✓ &nbsp; Optimisation complete &nbsp;·&nbsp; '
        f'Best hours: {hours_str} &nbsp;·&nbsp; Score: {score:.4f}</div>',
        unsafe_allow_html=True,
    )

    # ══════════════════════════════════════════════════════════════════════
    # BEST HOURS DISPLAY
    # ══════════════════════════════════════════════════════════════════════
    _section("🏆 Best Trading Hours Found")

    # Pill row
    pills_html = "".join(
        f'<div class="hour-pill">'
        f'<div class="hour-pill-time">{h:02d}:00</div>'
        f'<div class="hour-pill-label">→ {h+1:02d}:00</div>'
        f'</div>'
        for h in sorted(best_hours)
    )
    st.markdown(f'<div class="hour-grid">{pills_html}</div>', unsafe_allow_html=True)

    # 24H clock grid
    st.markdown('<div class="chart-wrap"><div class="chart-title">🕐 24-Hour Trading Window Map — orange = selected hours</div>', unsafe_allow_html=True)
    st.markdown(_clock_html(best_hours), unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════════════════════
    # ROW 1 — KPI CARDS
    # ══════════════════════════════════════════════════════════════════════
    _section("📊 Performance Overview")

    c1, c2, c3, c4 = st.columns(4)
    c1.markdown(_card("orange", "Final Balance",  f"${bal:,.2f}", "Net result",
                      *( ("↑ PROFIT","green") if bal > 0 else ("↓ LOSS","red") )), unsafe_allow_html=True)
    c2.markdown(_card("green",  "Profit Factor",  f"{pf:.2f}x",  "Gross profit / loss",
                      *_badge(pf, 1.5, 1.0, "↑ STRONG", "→ NEUTRAL", "↓ WEAK")), unsafe_allow_html=True)
    c3.markdown(_card("yellow", "Win Rate",       f"{wr:.1f}%",  f"{tot} trades",
                      *_badge(wr, 60, 40, "↑ HIGH", "→ MID", "↓ LOW")), unsafe_allow_html=True)
    c4.markdown(_card("purple", "Sharpe Ratio",   f"{sr:.2f}",   "Risk-adjusted return",
                      *_badge(sr, 1.0, 0.0, "EXCELLENT", "FAIR", "POOR")), unsafe_allow_html=True)

    st.markdown("<div style='height:.55rem'></div>", unsafe_allow_html=True)

    c5, c6, c7, c8 = st.columns(4)
    c5.markdown(_card("red",    "Max Drawdown",   f"${dd:,.2f}", "Peak-to-trough",
                      *( ("LOW RISK","green") if dd < 100 else ("HIGH RISK","red") )), unsafe_allow_html=True)
    c6.markdown(_card("teal",   "Sortino Ratio",  f"{so:.2f}",  "Downside risk-adj.",
                      *_badge(so, 1.0, 0.0, "EXCELLENT", "FAIR", "POOR")), unsafe_allow_html=True)
    c7.markdown(_card("green",  "Long Win Rate",  f"{lwr:.1f}%","Long trades",
                      *_badge(lwr, 60, 40, "↑ HIGH", "→ MID", "↓ LOW")), unsafe_allow_html=True)
    c8.markdown(_card("orange", "Short Win Rate", f"{swr:.1f}%","Short trades",
                      *_badge(swr, 60, 40, "↑ HIGH", "→ MID", "↓ LOW")), unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════════════════════
    # ROW 2 — EQUITY CURVE + HOUR BAR
    # ══════════════════════════════════════════════════════════════════════
    _section("📈 Equity & Hour Analysis")
    colA, colB = st.columns([3, 2])

    with colA:
        st.markdown('<div class="chart-wrap"><div class="chart-title">⏰ Equity Curve with Drawdown Overlay</div>', unsafe_allow_html=True)
        if balance_series is not None:
            st.plotly_chart(_equity_chart(h_trades, balance_series),
                            use_container_width=True, config={"displayModeBar": False})
        else:
            st.info("No account_balance column found.")
        st.markdown("</div>", unsafe_allow_html=True)

    with colB:
        st.markdown('<div class="chart-wrap"><div class="chart-title">📊 P&L by Hour of Day — orange = best hours</div>', unsafe_allow_html=True)
        fig_hbar = _hour_bar_chart(h_trades, best_hours)
        if fig_hbar:
            st.plotly_chart(fig_hbar, use_container_width=True, config={"displayModeBar": False})
        else:
            # fallback: cumulative pnl
            st.plotly_chart(_cumulative_pnl(h_trades, profit_series),
                            use_container_width=True, config={"displayModeBar": False})
        st.markdown("</div>", unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════════════════════
    # ROW 3 — POLAR WIN RATE + SCATTER + CUM PNL
    # ══════════════════════════════════════════════════════════════════════
    _section("🔬 Trade Analytics")
    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown('<div class="chart-wrap"><div class="chart-title">🕐 Win Rate by Hour (Polar)</div>', unsafe_allow_html=True)
        fig_polar = _win_rate_by_hour(h_trades, best_hours)
        if fig_polar:
            st.plotly_chart(fig_polar, use_container_width=True, config={"displayModeBar": False})
        else:
            st.info("Requires datetime index in trades.")
        st.markdown("</div>", unsafe_allow_html=True)

    with col2:
        st.markdown('<div class="chart-wrap"><div class="chart-title">🔵 Trade P&L Scatter</div>', unsafe_allow_html=True)
        st.plotly_chart(_pnl_scatter(h_trades, profit_series),
                        use_container_width=True, config={"displayModeBar": False})
        st.markdown("</div>", unsafe_allow_html=True)

    with col3:
        st.markdown('<div class="chart-wrap"><div class="chart-title">💹 Cumulative P&L</div>', unsafe_allow_html=True)
        st.plotly_chart(_cumulative_pnl(h_trades, profit_series),
                        use_container_width=True, config={"displayModeBar": False})
        st.markdown("</div>", unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════════════════════
    # ROW 4 — VALIDATION + STATS + INSIGHT
    # ══════════════════════════════════════════════════════════════════════
    _section("🧠 Analysis & Validation")
    colX, colY, colZ = st.columns(3)

    with colX:
        # Validation checks
        st.markdown('<div class="chart-wrap"><div class="chart-title">⚠️ Validation Checks</div>', unsafe_allow_html=True)

        checks = []
        if tot < 10:
            checks.append(("⚠️", "Too few trades — results may not be reliable", "warn"))
        else:
            checks.append(("✅", f"{tot} trades — statistically meaningful", "ok"))

        if pf == float("inf"):
            checks.append(("⚠️", "Infinite Profit Factor — no losses recorded (unrealistic)", "warn"))
        elif pf > 1:
            checks.append(("✅", f"Profitable strategy (PF {pf:.2f})", "ok"))
        else:
            checks.append(("❌", f"Unprofitable (PF {pf:.2f}) — reconsider hours or SL/TP", "err"))

        if dd > 500:
            checks.append(("⚠️", f"High drawdown ${dd:,.2f} — consider tighter stop loss", "warn"))
        else:
            checks.append(("✅", f"Drawdown ${dd:,.2f} is within acceptable range", "ok"))

        if tot > 1000:
            checks.append(("💡", "High-frequency strategy — transaction costs may matter", "info"))

        if len(best_hours) < 3:
            checks.append(("💡", "Very few hours selected — strategy is highly concentrated", "info"))

        color_map = {"ok": "var(--green)", "warn": "var(--yellow)",
                     "err": "var(--red)", "info": "var(--accent)"}
        rows_html = "".join(
            f'<div class="val-row">'
            f'<span>{icon}</span>'
            f'<span style="color:{color_map[typ]};font-family:Space Mono,monospace;font-size:.71rem">{msg}</span>'
            f'</div>'
            for icon, msg, typ in checks
        )
        st.markdown(f'<div class="val-card">{rows_html}</div>', unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

    with colY:
        # Quick stats
        st.markdown('<div class="chart-wrap"><div class="chart-title">📋 Quick Stats</div>', unsafe_allow_html=True)
        stats = {
            "Best Hours":    f"{len(best_hours)} of 24",
            "Avg Trade P&L": f"${avg_p:+.2f}",
            "Best Trade":    f"${max_p:+.2f}",
            "Worst Trade":   f"${min_p:+.2f}",
            "Win Streak":    str(mw),
            "Loss Streak":   str(ml),
            "SL Used":       f"${sl_used:.2f}",
            "TP Used":       f"${tp_used:.2f}",
        }
        rows_html = "".join(
            f'<div class="stat-row">'
            f'<span class="stat-key">{k}</span>'
            f'<span class="stat-val">{v}</span>'
            f'</div>'
            for k, v in stats.items()
        )
        st.markdown(rows_html, unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

    with colZ:
        # AI insight
        st.markdown('<div class="chart-wrap"><div class="chart-title">🧠 AI Insight</div>', unsafe_allow_html=True)

        pf_txt = ("Highly profitable (PF > 1.5)"        if pf > 1.5 else
                  ("Moderately profitable (PF 1–1.5)"    if pf > 1   else
                   "Unprofitable — try different hours"))
        wr_txt = ("Excellent win rate (> 60%)"           if wr > 60 else
                  ("Average win rate (40–60%)"            if wr > 40 else
                   "Low win rate — hours may not align with signals"))
        dd_txt = ("Low drawdown — safe"                  if dd < 100 else
                  "High drawdown — widen stop or reduce hours")
        hr_txt = (f"{len(best_hours)} hours selected — "
                  + ("well diversified across the day" if len(best_hours) >= 4
                     else "concentrated window, higher variance"))

        rows = [
            ("⏰", f"Best hours: {', '.join(f'{h:02d}:00' for h in sorted(best_hours))}", f"{len(best_hours)} windows active"),
            ("🧬" if pf > 1.5 else ("👍" if pf > 1 else "⚠️"), pf_txt,  f"PF = {pf:.2f}"),
            ("✅" if wr > 60  else ("〰️" if wr > 40 else "🔻"), wr_txt,  f"WR = {wr:.1f}%"),
            ("🛡️" if dd < 100 else "🔥",                         dd_txt,  f"DD = ${dd:.2f}"),
            ("📐", hr_txt, f"SR = {sr:.2f}"),
        ]
        rows_html = "".join(
            f'<div class="insight-row">'
            f'<span class="insight-icon">{ico}</span>'
            f'<span class="insight-text"><strong>{txt}</strong>{sub}</span>'
            f'</div>'
            for ico, txt, sub in rows
        )
        st.markdown(f'<div class="insight-card">{rows_html}</div>', unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

    # ── Export ──────────────────────────────────────────────────────────────
    st.markdown("<div style='height:.75rem'></div>", unsafe_allow_html=True)
    exp1, exp2 = st.columns(2)
    with exp1:
        csv = h_trades.to_csv(index=True).encode("utf-8")
        st.download_button(
            "⬇  Download Hours Trades CSV",
            csv,
            file_name="pipopt_hours_trades.csv",
            mime="text/csv",
            use_container_width=True,
        )
    with exp2:
        summary = pd.DataFrame({
            "Hour": sorted(best_hours),
            "Window": [f"{h:02d}:00 – {h+1:02d}:00" for h in sorted(best_hours)],
        })
        st.download_button(
            "⬇  Download Best Hours CSV",
            summary.to_csv(index=False).encode("utf-8"),
            file_name="pipopt_best_hours.csv",
            mime="text/csv",
            use_container_width=True,
        )

    # ══════════════════════════════════════════════════════════════════════
    # ACTION BUTTONS
    # ══════════════════════════════════════════════════════════════════════
    st.markdown("<div style='height:1.25rem'></div>", unsafe_allow_html=True)
    a1, a2, a3, a4 = st.columns(4)
    with a1:
        if st.button("🏠  Dashboard"):
            st.session_state.page = "dashboard"; st.rerun()
    with a2:
        if st.button("🔁  Backtest"):
            st.session_state.page = "backtest"; st.rerun()
    with a3:
        if st.button("🧬  Optimise"):
            st.session_state.page = "optimization"; st.rerun()
    with a4:
        if st.button("📉  Charts"):
            st.session_state.page = "charts"; st.rerun()

    st.markdown("<div style='height:3rem'></div>", unsafe_allow_html=True)