import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import warnings
warnings.filterwarnings("ignore", category=RuntimeWarning)
# ═══════════════════════════════════════════════════════════════════════════
#  PLOTLY THEME  (identical to backtest.py)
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
#  CSS  (mirrors backtest.py tokens exactly)
# ═══════════════════════════════════════════════════════════════════════════
OPT_CSS = """
<style>
.metric-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 1.1rem 1.25rem;
    box-shadow: 0 0 0 1px var(--border), 0 8px 32px rgba(0,0,0,.5);
    position: relative;
    overflow: hidden;
    height: 100%;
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
.metric-card.pink::before    { background: #f06292; }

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
.badge-purple { background: rgba(124,77,255,.15);  color: var(--purple); }
.badge-pink   { background: rgba(240,98,146,.15);  color: #f06292; }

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

/* ── PARAMETER PANEL ── */
.param-panel {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 1.4rem 1.5rem 1.1rem;
    box-shadow: 0 8px 32px rgba(0,0,0,.4);
    position: relative;
    overflow: hidden;
    margin-bottom: 1rem;
}
.param-panel::before {
    content: ''; position: absolute;
    top: 0; left: 0; right: 0; height: 2px;
    background: linear-gradient(90deg, var(--purple), #f06292);
}
.param-title {
    font-size: .72rem; font-family: 'Space Mono', monospace;
    letter-spacing: .12em; text-transform: uppercase;
    color: var(--sub); margin-bottom: 1.1rem;
}

/* ── SLIDER ── */
[data-testid="stSlider"] > div > div > div > div {
    background: var(--purple) !important;
}
[data-testid="stSlider"] label {
    font-family: 'Space Mono', monospace !important;
    font-size: .72rem !important;
    color: var(--sub) !important;
    letter-spacing: .06em !important;
}

/* ── SELECT / RADIO ── */
[data-testid="stSelectbox"] label,
[data-testid="stRadio"] label {
    font-family: 'Space Mono', monospace !important;
    font-size: .72rem !important;
    color: var(--sub) !important;
    letter-spacing: .06em !important;
}
[data-testid="stSelectbox"] > div > div {
    background: var(--surface) !important;
    border-color: var(--border) !important;
    color: var(--text) !important;
    font-family: 'Space Mono', monospace !important;
    font-size: .78rem !important;
    border-radius: 8px !important;
}

/* ── RUN BUTTON ── */
.run-btn-wrap .stButton > button {
    background: rgba(124,77,255,.1) !important;
    border: 1px solid var(--purple) !important;
    color: var(--purple) !important;
    font-family: 'Space Mono', monospace !important;
    font-size: .78rem !important;
    letter-spacing: .12em !important;
    border-radius: 8px !important;
    padding: .7rem 2rem !important;
    transition: all .2s !important;
    width: 100% !important;
}
.run-btn-wrap .stButton > button:hover {
    background: rgba(124,77,255,.22) !important;
    box-shadow: 0 0 22px rgba(124,77,255,.25) !important;
}

/* ── NAV / ACTION BUTTONS ── */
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
    font-size: .74rem; color: var(--green);
    margin-bottom: 1rem;
}
.result-banner.warn {
    background: rgba(255,214,0,.04);
    border-color: rgba(255,214,0,.2);
    color: var(--yellow);
}
.result-banner.info {
    background: rgba(124,77,255,.05);
    border-color: rgba(124,77,255,.2);
    color: var(--purple);
}

/* ── COMPARISON TABLE ── */
.cmp-table { width: 100%; border-collapse: collapse; }
.cmp-table th {
    font-family: 'Space Mono', monospace;
    font-size: .65rem; letter-spacing: .1em; text-transform: uppercase;
    color: var(--sub); padding: .45rem .6rem;
    border-bottom: 1px solid var(--border); text-align: left;
}
.cmp-table td {
    font-family: 'Space Mono', monospace;
    font-size: .74rem; padding: .42rem .6rem;
    border-bottom: 1px solid rgba(28,39,64,.5);
    color: var(--text);
}
.cmp-table tr:last-child td { border-bottom: none; }
.cmp-table .improved { color: var(--green); }
.cmp-table .declined { color: var(--red); }
.cmp-table .neutral  { color: var(--sub); }

/* ── STAT TABLE ── */
.stat-row {
    display: flex; justify-content: space-between; gap: .75rem;
    padding: .42rem 0; border-bottom: 1px solid var(--border);
    font-family: 'Space Mono', monospace; font-size: .74rem;
}
.stat-row:last-child { border-bottom: none; }
.stat-key { color: var(--sub); }
.stat-val { color: var(--text); font-weight: 700; text-align: right; }
.stat-val.green { color: var(--green); }
.stat-val.red   { color: var(--red); }

/* ── INSIGHT CARD ── */
.insight-card {
    background: linear-gradient(135deg, #0d1a2d 0%, #0a1225 100%);
    border: 1px solid var(--border);
    border-left: 3px solid var(--purple);
    border-radius: 12px;
    padding: 1.25rem 1.35rem;
    font-family: 'Space Mono', monospace;
    font-size: .74rem; line-height: 1.85;
    color: var(--text);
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

/* ── DOWNLOAD BUTTON ── */
[data-testid="stDownloadButton"] > button {
    background: rgba(124,77,255,.1) !important;
    border: 1px solid rgba(124,77,255,.4) !important;
    color: var(--purple) !important;
    font-family: 'Space Mono', monospace !important;
    font-size: .72rem !important; letter-spacing: .08em !important;
    border-radius: 8px !important; padding: .55rem 1.2rem !important;
    width: 100% !important; transition: all .2s !important;
}
[data-testid="stDownloadButton"] > button:hover {
    background: rgba(124,77,255,.2) !important;
}

/* ── ANIMATED WAITING SCREEN ── */
.wait-screen {
    display: flex; flex-direction: column;
    align-items: center; justify-content: center;
    padding: 4rem 2rem 5rem; text-align: center;
}
.dna-loader { display: flex; gap: 6px; margin-bottom: 2rem; }
.dna-loader span {
    width: 6px; border-radius: 3px;
    animation: dna-wave 1.2s ease-in-out infinite;
}
.dna-loader span:nth-child(1) { background:#7c4dff; height:20px; animation-delay:0s; }
.dna-loader span:nth-child(2) { background:#9c6fff; height:35px; animation-delay:.1s; }
.dna-loader span:nth-child(3) { background:#00e5ff; height:50px; animation-delay:.2s; }
.dna-loader span:nth-child(4) { background:#7c4dff; height:35px; animation-delay:.3s; }
.dna-loader span:nth-child(5) { background:#9c6fff; height:20px; animation-delay:.4s; }
.dna-loader span:nth-child(6) { background:#00e5ff; height:35px; animation-delay:.5s; }
.dna-loader span:nth-child(7) { background:#7c4dff; height:50px; animation-delay:.6s; }
.dna-loader span:nth-child(8) { background:#9c6fff; height:35px; animation-delay:.7s; }
.dna-loader span:nth-child(9) { background:#00e5ff; height:20px; animation-delay:.8s; }
@keyframes dna-wave {
    0%,100% { transform: scaleY(1);   opacity:.5; }
    50%      { transform: scaleY(1.9); opacity:1; }
}
.wait-title {
    font-family: 'Space Mono', monospace; font-size: 1rem;
    font-weight: 700; color: var(--text); letter-spacing: .06em; margin-bottom: .6rem;
}
.wait-sub {
    font-family: 'Space Mono', monospace; font-size: .72rem;
    color: var(--sub); letter-spacing: .06em; line-height: 2; max-width: 520px;
}
.wait-sub b { color: var(--purple); }
.wait-dots { display: flex; gap: 10px; margin-top: 2rem; }
.wait-dots span {
    width: 8px; height: 8px; border-radius: 50%;
    background: var(--purple);
    animation: dot-bounce .9s ease-in-out infinite;
}
.wait-dots span:nth-child(2) { animation-delay:.15s; }
.wait-dots span:nth-child(3) { animation-delay:.3s; }
@keyframes dot-bounce {
    0%,100% { transform: translateY(0);    opacity:.4; }
    50%      { transform: translateY(-8px); opacity:1; }
}
.step-grid {
    display: grid; grid-template-columns: repeat(3,1fr);
    gap: .85rem; margin-top: 2.5rem; width: 100%; max-width: 640px;
}
.step-card {
    background: var(--surface); border: 1px solid var(--border);
    border-radius: 10px; padding: .9rem 1rem;
    font-family: 'Space Mono', monospace; font-size: .68rem;
    color: var(--sub); letter-spacing: .05em; line-height: 1.65; text-align: left;
}
.step-card b { color: var(--text); display: block; margin-bottom: .25rem; font-size: .72rem; }
.step-num {
    display: inline-block; width: 18px; height: 18px; border-radius: 50%;
    background: rgba(124,77,255,.2); border: 1px solid var(--purple);
    color: var(--purple); font-size: .6rem; text-align: center;
    line-height: 16px; margin-bottom: .4rem;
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

def _delta_cls(new, old):
    if new > old * 1.005:  return "improved", "↑"
    if new < old * 0.995:  return "declined",  "↓"
    return "neutral", "→"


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
        line=dict(color="#7c4dff", width=2),
        fill="tozeroy", fillcolor="rgba(124,77,255,.06)",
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


def _before_after_chart(old_balance, new_balance):
    """Line chart overlaying old vs optimised equity curves."""
    fig = go.Figure()
    x_old = list(range(len(old_balance)))
    x_new = list(range(len(new_balance)))
    fig.add_trace(go.Scatter(
        x=x_old, y=old_balance,
        mode="lines", name="Before",
        line=dict(color="#6b7fa8", width=1.5, dash="dot"),
    ))
    fig.add_trace(go.Scatter(
        x=x_new, y=new_balance,
        mode="lines", name="Optimised",
        line=dict(color="#7c4dff", width=2),
        fill="tozeroy", fillcolor="rgba(124,77,255,.06)",
    ))
    fig.update_layout(
        **PLOTLY_LAYOUT, height=300,
        legend=dict(**_LEGEND, orientation="h", y=1.06, x=0),
    )
    fig.update_yaxes(tickprefix="$")
    return fig


def _pnl_scatter(trades, profit_series):
    y_vals = profit_series.tolist()
    colors = ["#7c4dff" if v > 0 else "#ff1744" for v in y_vals]
    fig = go.Figure()
    fig.add_hline(y=0, line_color="#2a3a5a", line_width=1)
    fig.add_trace(go.Scatter(
        x=list(range(len(trades))), y=y_vals, mode="markers",
        marker=dict(color=colors, size=5, opacity=0.75),
        hovertemplate="Trade #%{x}<br>P&L: $%{y:.2f}<extra></extra>",
        name="Trades",
    ))
    fig.update_layout(**PLOTLY_LAYOUT, height=280, showlegend=False)
    fig.update_yaxes(tickprefix="$")
    return fig


def _win_donut(profit_series, wr):
    wins   = int((profit_series > 0).sum())
    losses = int((profit_series <= 0).sum())
    fig = go.Figure(go.Pie(
        labels=["Wins", "Losses"], values=[wins, losses], hole=0.65,
        marker=dict(colors=["#7c4dff", "#ff1744"],
                    line=dict(color="#080c12", width=3)),
        textfont=dict(family="Space Mono", size=10),
        hovertemplate="<b>%{label}</b>: %{value} (%{percent})<extra></extra>",
    ))
    fig.add_annotation(
        text=f"<b>{wr:.0f}%</b><br>WIN", x=0.5, y=0.5,
        font=dict(size=17, color="#e8edf8", family="Space Mono"),
        showarrow=False,
    )
    fig.update_layout(**PLOTLY_LAYOUT, height=260, showlegend=True,
                      legend=dict(**_LEGEND, orientation="h", y=-0.12, x=0.18))
    return fig


def _sl_tp_heatmap(signals, prices):
    """
    Grid-search a small SL/TP grid and show a profit heatmap.
    Returns the figure (or None if PipOpt is unavailable).
    """
    try:
        from PipOpt import PipOpt
        sl_range = [2.0, 3.0, 4.0, 5.0, 7.0, 10.0]
        tp_range = [4.0, 6.0, 8.0, 10.0, 14.0, 20.0]
        z = []
        for sl in sl_range:
            row = []
            for tp in tp_range:
                try:
                    p = PipOpt(signals, prices, stoploss_usd=sl, takeprofit_usd=tp)
                    _, m = p.run_backtest()
                    row.append(_safe(m.get("FinalBalance", 0)))
                except Exception:
                    row.append(0.0)
            z.append(row)

        fig = go.Figure(go.Heatmap(
            z=z,
            x=[f"TP ${v}" for v in tp_range],
            y=[f"SL ${v}" for v in sl_range],
            colorscale=[[0, "#ff1744"], [0.5, "#1c2740"], [1, "#00e676"]],
            zmid=0,
            hoverongaps=False,
            hovertemplate="<b>%{y}  %{x}</b><br>Balance: $%{z:,.2f}<extra></extra>",
            colorbar=dict(
                tickprefix="$", tickfont=dict(size=9, color="#6b7fa8"),
                thickness=10, len=0.85,
            ),
            text=[[f"${v:,.0f}" for v in row] for row in z],
            texttemplate="%{text}",
            textfont=dict(size=9, color="#e8edf8"),
        ))
        fig.update_layout(**PLOTLY_LAYOUT, height=320)
        fig.update_xaxes(side="top")
        return fig
    except Exception:
        return None


# ═══════════════════════════════════════════════════════════════════════════
#  MAIN
# ═══════════════════════════════════════════════════════════════════════════
def show_optimization():
    st.markdown(OPT_CSS, unsafe_allow_html=True)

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
        '<div class="param-panel"><div class="param-title">Genetic Algorithm Configuration</div>',
        unsafe_allow_html=True,
    )

    pc1, pc2, pc3, pc4 = st.columns([2, 2, 2, 1])

    with pc1:
        gens = st.slider("Generations", min_value=1, max_value=50, value=10,
                         help="Number of GA generations to evolve")
    with pc2:
        pop = st.slider("Population Size", min_value=10, max_value=100, value=30,
                        help="Individuals per generation")
    with pc3:
        metric = st.selectbox(
            "Optimise For",
            options=["FinalBalance", "ProfitFactor", "SharpeRatio", "WinRate"],
            index=0,
            help="Metric the GA will maximise",
        )
    with pc4:
        complexity = gens * pop
        if complexity < 200:
            c_lbl, c_type = "FAST", "green"
        elif complexity < 600:
            c_lbl, c_type = "MEDIUM", "blue"
        else:
            c_lbl, c_type = "HEAVY", "orange"
        st.markdown(
            _card("purple", "Complexity", f"{complexity}", f"{gens}g × {pop}p", c_lbl, c_type),
            unsafe_allow_html=True,
        )

    st.markdown("</div>", unsafe_allow_html=True)

    # ── Run button ──────────────────────────────────────────────────────────
    st.markdown('<div class="run-btn-wrap">', unsafe_allow_html=True)
    run_clicked = st.button("🧬  RUN GENETIC OPTIMISATION", key="opt_run")
    st.markdown('</div>', unsafe_allow_html=True)

    if run_clicked:
        with st.spinner("Running Genetic Algorithm…"):
            try:
                from PipOpt import PipOpt

                pipopt = PipOpt(signals, prices)
                best_sl, best_tp, score = pipopt.run_optimizer(
                    optimizer_type="ga",
                    optimize_metric=metric,
                    pop_size=pop,
                    gens=gens,
                )
                best_sl = max(0.01, best_sl)
                best_tp = max(0.01, best_tp)

                # run backtest with optimised params
                pipopt2 = PipOpt(signals, prices,
                                 stoploss_usd=best_sl, takeprofit_usd=best_tp)
                opt_trades, opt_metrics = pipopt2.run_backtest()

                st.session_state.update({
                    "optimized_metrics": opt_metrics,
                    "optimized_trades":  opt_trades,
                    "opt_sl": best_sl,
                    "opt_tp": best_tp,
                    "opt_score": score,
                    "opt_metric": metric,
                    "opt_heatmap_done": False,  # will compute below on next render
                    "opt_heatmap_fig":  None,
                })

            except Exception as e:
                st.error(f"Optimisation failed: {e}")
                return

    # ── check results ───────────────────────────────────────────────────────
    opt_metrics = st.session_state.get("optimized_metrics")
    opt_trades  = st.session_state.get("optimized_trades")

    if opt_metrics is None or opt_trades is None or not isinstance(opt_trades, pd.DataFrame) or opt_trades.empty:
        # ── Animated waiting / explainer screen ───────────────────────────
        complexity = gens * pop
        est_min = round(complexity * 0.015)
        est_max = round(complexity * 0.04)

        st.markdown(f"""
        <div class="wait-screen">
            <div class="dna-loader">
                <span></span><span></span><span></span>
                <span></span><span></span><span></span>
                <span></span><span></span><span></span>
            </div>
            <div class="wait-title">Genetic Algorithm Ready</div>
            <div class="wait-sub">
                Configured for <b>{gens} generations</b> × <b>{pop} individuals</b>
                &nbsp;=&nbsp; <b>{complexity} evaluations</b><br>
                Estimated runtime: <b>{est_min}–{est_max} seconds</b>
                &nbsp;·&nbsp; Optimising: <b>{metric}</b><br>
                Hit the button above to evolve the best SL / TP parameters.
            </div>
            <div class="wait-dots">
                <span></span><span></span><span></span>
            </div>
            <div class="step-grid">
                <div class="step-card">
                    <div class="step-num">1</div>
                    <b>Initialise</b>
                    Random population of SL / TP pairs is seeded across the search space.
                </div>
                <div class="step-card">
                    <div class="step-num">2</div>
                    <b>Evolve</b>
                    Each individual is backtested. Fittest survive, mutate &amp; crossover.
                </div>
                <div class="step-card">
                    <div class="step-num">3</div>
                    <b>Converge</b>
                    After {gens} generations the best SL / TP is returned with full metrics.
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        return

    # ── pull values ─────────────────────────────────────────────────────────
    best_sl   = _safe(st.session_state.get("opt_sl", 5.0))
    best_tp   = _safe(st.session_state.get("opt_tp", 10.0))
    score_val = _safe(st.session_state.get("opt_score", 0))
    opt_m_lbl = st.session_state.get("opt_metric", "FinalBalance")

    pf  = _safe(opt_metrics.get("ProfitFactor",       0))
    wr  = _safe(opt_metrics.get("WinRate",             0)) * 100
    dd  = _safe(opt_metrics.get("MaxDrawDown",         0))
    bal = _safe(opt_metrics.get("FinalBalance",        0))
    sr  = _safe(opt_metrics.get("SharpeRatio",         0))
    so  = _safe(opt_metrics.get("SortinoRatio",        0))
    tot = int(_safe(opt_metrics.get("TotalTrades",     len(opt_trades))))
    mw  = int(_safe(opt_metrics.get("MaxRepeatedWin",  0)))
    ml  = int(_safe(opt_metrics.get("MaxRepeatedLoss", 0)))
    lwr = _safe(opt_metrics.get("LongTradesWinRate",   0)) * 100
    swr = _safe(opt_metrics.get("ShortTradesWinRate",  0)) * 100

    profit_series = (
        pd.to_numeric(opt_trades["profit"], errors="coerce").fillna(0)
        if "profit" in opt_trades.columns
        else pd.Series([0.0] * len(opt_trades), index=opt_trades.index)
    )
    balance_series = (
        pd.to_numeric(opt_trades["account_balance"], errors="coerce").ffill().fillna(0)
        if "account_balance" in opt_trades.columns
        else None
    )

    avg_p = _safe(profit_series.mean())
    max_p = _safe(profit_series.max())
    min_p = _safe(profit_series.min())
    rr    = best_tp / best_sl if best_sl > 0 else 0

    # ── success banner ──────────────────────────────────────────────────────
    st.markdown(
        f'<div class="result-banner">✓ &nbsp; Optimisation complete &nbsp;·&nbsp; '
        f'Best SL ${best_sl:.2f} &nbsp;·&nbsp; Best TP ${best_tp:.2f} &nbsp;·&nbsp; '
        f'{opt_m_lbl}: {score_val:,.2f}</div>',
        unsafe_allow_html=True,
    )

    # ══════════════════════════════════════════════════════════════════════
    # ROW 1 — BEST PARAMS + TOP KPIs
    # ══════════════════════════════════════════════════════════════════════
    _section("🏆 Best Parameters Found")

    p1, p2, p3, p4 = st.columns(4)
    p1.markdown(_card("purple", "Best Stop Loss",   f"${best_sl:.2f}", "Optimised SL",   "GA RESULT", "purple"), unsafe_allow_html=True)
    p2.markdown(_card("green",  "Best Take Profit", f"${best_tp:.2f}", "Optimised TP",   "GA RESULT", "green"),  unsafe_allow_html=True)
    p3.markdown(_card("accent", "R:R Ratio",        f"{rr:.1f}x",      f"SL {best_sl:.1f} · TP {best_tp:.1f}",
                      *( ("OPTIMAL","green") if rr >= 2 else (("FAIR","blue") if rr >= 1.5 else ("LOW","red")) )),
                unsafe_allow_html=True)
    p4.markdown(_card("yellow", opt_m_lbl,          f"{score_val:,.2f}", "Optimised score",
                      *( ("↑ IMPROVED","green") if score_val > 0 else ("↓ CHECK","red") )),
                unsafe_allow_html=True)

    st.markdown("<div style='height:.55rem'></div>", unsafe_allow_html=True)

    _section("📊 Optimised Performance")

    c1, c2, c3, c4 = st.columns(4)
    c1.markdown(_card("accent", "Final Balance",  f"${bal:,.2f}", "Net result",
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
    # ROW 2 — EQUITY CURVE + BEFORE/AFTER
    # ══════════════════════════════════════════════════════════════════════
    _section("📈 Equity Analysis")
    colA, colB = st.columns([3, 2])

    with colA:
        st.markdown('<div class="chart-wrap"><div class="chart-title">🧬 Optimised Equity Curve with Drawdown</div>', unsafe_allow_html=True)
        if balance_series is not None:
            st.plotly_chart(_equity_chart(opt_trades, balance_series),
                            use_container_width=True, config={"displayModeBar": False})
        else:
            st.info("No account_balance column found.")
        st.markdown("</div>", unsafe_allow_html=True)

    with colB:
        st.markdown('<div class="chart-wrap"><div class="chart-title">⚖️ Before vs After Optimisation</div>', unsafe_allow_html=True)
        old_trades = st.session_state.get("trades")
        if (old_trades is not None and isinstance(old_trades, pd.DataFrame)
                and not old_trades.empty
                and "account_balance" in old_trades.columns
                and balance_series is not None):
            old_bal = pd.to_numeric(old_trades["account_balance"], errors="coerce").ffill().fillna(0)
            st.plotly_chart(_before_after_chart(old_bal, balance_series),
                            use_container_width=True, config={"displayModeBar": False})
        else:
            # fallback: just show optimised scatter
            st.plotly_chart(_pnl_scatter(opt_trades, profit_series),
                            use_container_width=True, config={"displayModeBar": False})
        st.markdown("</div>", unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════════════════════
    # ROW 3 — TRADE ANALYTICS
    # ══════════════════════════════════════════════════════════════════════
    _section("🔬 Trade Analytics")
    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown('<div class="chart-wrap"><div class="chart-title">🎯 Win / Loss Breakdown</div>', unsafe_allow_html=True)
        st.plotly_chart(_win_donut(profit_series, wr),
                        use_container_width=True, config={"displayModeBar": False})
        st.markdown("</div>", unsafe_allow_html=True)

    with col2:
        st.markdown('<div class="chart-wrap"><div class="chart-title">🔵 Trade P&L Scatter</div>', unsafe_allow_html=True)
        st.plotly_chart(_pnl_scatter(opt_trades, profit_series),
                        use_container_width=True, config={"displayModeBar": False})
        st.markdown("</div>", unsafe_allow_html=True)

    with col3:
        st.markdown('<div class="chart-wrap"><div class="chart-title">🗺️ SL / TP Balance Heatmap</div>', unsafe_allow_html=True)

        # Build heatmap once and cache — never re-scan on every rerun
        if not st.session_state.get("opt_heatmap_done"):
            with st.spinner("Building parameter landscape…"):
                fig_heat = _sl_tp_heatmap(signals, prices)
            st.session_state["opt_heatmap_fig"]  = fig_heat
            st.session_state["opt_heatmap_done"] = True
        else:
            fig_heat = st.session_state.get("opt_heatmap_fig")

        if fig_heat:
            st.plotly_chart(fig_heat, use_container_width=True, config={"displayModeBar": False})
        else:
            st.markdown(
                '<div style="font-family:Space Mono,monospace;font-size:.7rem;'
                'color:var(--sub);padding:1rem 0;text-align:center">'
                'Heatmap unavailable</div>',
                unsafe_allow_html=True,
            )
        st.markdown("</div>", unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════════════════════
    # ROW 4 — BEFORE / AFTER COMPARISON TABLE + AI INSIGHT
    # ══════════════════════════════════════════════════════════════════════
    _section("🔍 Before vs After Comparison")
    colC, colD = st.columns([3, 2])

    with colC:
        st.markdown('<div class="chart-wrap"><div class="chart-title">📊 Metric Comparison</div>', unsafe_allow_html=True)

        old_m = st.session_state.get("metrics", {}) or {}

        cmp_fields = [
            ("Final Balance",  "FinalBalance",        lambda v: f"${v:,.2f}"),
            ("Profit Factor",  "ProfitFactor",        lambda v: f"{v:.4f}"),
            ("Win Rate",       "WinRate",             lambda v: f"{v*100:.2f}%"),
            ("Sharpe Ratio",   "SharpeRatio",         lambda v: f"{v:.4f}"),
            ("Sortino Ratio",  "SortinoRatio",        lambda v: f"{v:.4f}"),
            ("Max Drawdown",   "MaxDrawDown",         lambda v: f"${v:,.2f}"),
            ("Total Trades",   "TotalTrades",         lambda v: str(int(v))),
            ("Long Win Rate",  "LongTradesWinRate",   lambda v: f"{v*100:.2f}%"),
            ("Short Win Rate", "ShortTradesWinRate",  lambda v: f"{v*100:.2f}%"),
        ]

        header = (
            '<table class="cmp-table">'
            '<tr><th>Metric</th><th>Before</th><th>After</th><th>Change</th></tr>'
        )
        body_rows = ""
        for label, key, fmt in cmp_fields:
            old_v = _safe(old_m.get(key, 0))
            new_v = _safe(opt_metrics.get(key, 0))
            # For drawdown: lower is better
            if key == "MaxDrawDown":
                cls, arrow = _delta_cls(old_v, new_v)  # reversed sense
            else:
                cls, arrow = _delta_cls(new_v, old_v)
            old_fmt = fmt(old_v) if old_m else "—"
            body_rows += (
                f'<tr><td>{label}</td>'
                f'<td class="neutral">{old_fmt}</td>'
                f'<td class="{cls}">{fmt(new_v)}</td>'
                f'<td class="{cls}">{arrow}</td></tr>'
            )
        st.markdown(header + body_rows + "</table>", unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

    with colD:
        # ── AI insight card ────────────────────────────────────────────────
        st.markdown('<div class="chart-wrap"><div class="chart-title">🧠 AI Insight</div>', unsafe_allow_html=True)

        pf_txt  = ("Highly profitable (PF > 1.5)"   if pf > 1.5 else
                   ("Moderately profitable (PF 1–1.5)" if pf > 1 else
                    "Unprofitable — needs further tuning"))
        wr_txt  = ("Excellent win rate (> 60%)"     if wr > 60 else
                   ("Average win rate (40–60%)"      if wr > 40 else
                    "Low win rate — revisit signals"))
        rr_txt  = ("Strong R:R ratio (≥ 2)"         if rr >= 2 else
                   ("Acceptable R:R (1.5–2)"         if rr >= 1.5 else
                    "Weak R:R — consider wider TP"))
        dd_txt  = ("Low drawdown — safe"             if dd < 100 else
                   "High drawdown — tighten stops")
        sr_txt  = ("Strong risk-adjusted returns"   if sr > 1 else
                   ("Acceptable Sharpe"             if sr > 0 else
                    "Negative Sharpe — review risk"))

        old_bal_val = _safe(old_m.get("FinalBalance", 0)) if old_m else 0
        delta_pct   = ((bal - old_bal_val) / abs(old_bal_val) * 100) if old_bal_val != 0 else 0
        cmp_ico     = "🚀" if delta_pct > 5 else ("👍" if delta_pct > 0 else "⚠️")
        cmp_txt     = (f"Balance improved by {delta_pct:.1f}% vs pre-optimisation"
                       if old_m else "No baseline available for comparison")

        rows = [
            ("🧬" if pf > 1.5 else ("👍" if pf > 1 else "⚠️"), pf_txt,  f"PF = {pf:.2f}"),
            ("✅" if wr > 60  else ("〰️" if wr > 40 else "🔻"), wr_txt,  f"WR = {wr:.1f}%"),
            ("⚖️", rr_txt,  f"R:R = {rr:.1f}x"),
            ("🛡️" if dd < 100 else "🔥",                         dd_txt,  f"DD = ${dd:.2f}"),
            ("📈" if sr > 1  else ("📊" if sr > 0 else "📉"),    sr_txt,  f"SR = {sr:.2f}"),
            (cmp_ico, cmp_txt, f"Δ = {delta_pct:+.1f}%"),
        ]
        rows_html = "".join(
            f'<div class="insight-row">'
            f'<span class="insight-icon">{ico}</span>'
            f'<span class="insight-text"><strong>{txt}</strong>{sub}</span>'
            f'</div>'
            for ico, txt, sub in rows
        )
        st.markdown(f'<div class="insight-card">{rows_html}</div>', unsafe_allow_html=True)

        # ── Export ────────────────────────────────────────────────────────
        st.markdown("<div style='height:.75rem'></div>", unsafe_allow_html=True)
        csv = opt_trades.to_csv(index=True).encode("utf-8")
        st.download_button(
            "⬇  Download Optimised Trades CSV",
            csv,
            file_name="pipopt_optimised_trades.csv",
            mime="text/csv",
            use_container_width=True,
        )
        st.markdown("</div>", unsafe_allow_html=True)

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
        if st.button("📉  Charts"):
            st.session_state.page = "charts"; st.rerun()
    with a4:
        if st.button("⏱️  Hours"):
            st.session_state.page = "hours"; st.rerun()

    st.markdown("<div style='height:3rem'></div>", unsafe_allow_html=True)