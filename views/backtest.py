import streamlit as st
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd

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
#  CSS  (mirrors dashboard design tokens exactly)
# ═══════════════════════════════════════════════════════════════════════════
BACKTEST_CSS = """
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
.metric-card.accent::before { background: var(--accent); }
.metric-card.green::before  { background: var(--green); }
.metric-card.red::before    { background: var(--red); }
.metric-card.yellow::before { background: var(--yellow); }
.metric-card.purple::before { background: var(--purple); }
.metric-card.teal::before   { background: #00bcd4; }
.metric-card.orange::before { background: #ff9100; }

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
    background: linear-gradient(90deg, var(--accent), var(--purple));
}
.param-title {
    font-size: .72rem; font-family: 'Space Mono', monospace;
    letter-spacing: .12em; text-transform: uppercase;
    color: var(--sub); margin-bottom: 1.1rem;
}

/* ── SLIDER STYLING ── */
[data-testid="stSlider"] > div > div > div > div {
    background: var(--accent) !important;
}
[data-testid="stSlider"] label {
    font-family: 'Space Mono', monospace !important;
    font-size: .72rem !important;
    color: var(--sub) !important;
    letter-spacing: .06em !important;
}

/* ── RUN BUTTON ── */
.run-btn-wrap .stButton > button {
    background: rgba(0,229,255,.08) !important;
    border: 1px solid var(--accent) !important;
    color: var(--accent) !important;
    font-family: 'Space Mono', monospace !important;
    font-size: .78rem !important;
    letter-spacing: .12em !important;
    border-radius: 8px !important;
    padding: .7rem 2rem !important;
    transition: all .2s !important;
    width: 100% !important;
}
.run-btn-wrap .stButton > button:hover {
    background: rgba(0,229,255,.18) !important;
    box-shadow: 0 0 20px rgba(0,229,255,.2) !important;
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

/* ── RESULT BANNER ── */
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

[data-testid="stMetric"] { display: none; }
</style>
"""

# ═══════════════════════════════════════════════════════════════════════════
#  HELPERS  (identical API to dashboard)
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
def _equity_chart(trades, balance_series, profit_series):
    peak     = balance_series.cummax()
    drawdown = balance_series - peak

    fig = make_subplots(rows=2, cols=1, shared_xaxes=True,
                        row_heights=[0.72, 0.28], vertical_spacing=0.05)
    fig.add_trace(go.Scatter(
        x=trades.index, y=balance_series, mode="lines", name="Balance",
        line=dict(color="#00e5ff", width=2),
        fill="tozeroy", fillcolor="rgba(0,229,255,.05)",
    ), row=1, col=1)
    fig.add_trace(go.Scatter(
        x=trades.index, y=peak, mode="lines", name="Peak",
        line=dict(color="#ffd600", width=1, dash="dot"),
    ), row=1, col=1)
    fig.add_trace(go.Bar(
        x=trades.index, y=drawdown, name="Drawdown",
        marker_color="rgba(255,23,68,.55)",
    ), row=2, col=1)
    fig.update_layout(**PLOTLY_LAYOUT, height=400,
                      legend=dict(**_LEGEND, orientation="h", y=1.04, x=0))
    fig.update_yaxes(tickprefix="$", row=1, col=1, gridcolor="#1c2740", zerolinecolor="#1c2740")
    fig.update_yaxes(tickprefix="$", row=2, col=1, gridcolor="#1c2740", zerolinecolor="#1c2740")
    return fig


def _pnl_scatter(trades, profit_series):
    y_vals = profit_series.tolist()
    colors = ["#00e676" if v > 0 else "#ff1744" for v in y_vals]
    fig = go.Figure()
    fig.add_hline(y=0, line_color="#2a3a5a", line_width=1)
    fig.add_trace(go.Scatter(
        x=list(range(len(trades))), y=y_vals, mode="markers",
        marker=dict(color=colors, size=5, opacity=0.75),
        hovertemplate="Trade #%{x}<br>P&L: $%{y:.2f}<extra></extra>",
        name="Trades",
    ))
    fig.update_layout(**PLOTLY_LAYOUT, height=300, showlegend=False)
    fig.update_yaxes(tickprefix="$")
    return fig


def _distribution_chart(profit_series):
    fig = go.Figure()
    fig.add_trace(go.Histogram(
        x=profit_series[profit_series > 0], nbinsx=25, name="Profit",
        marker_color="rgba(0,230,118,.7)",
    ))
    fig.add_trace(go.Histogram(
        x=profit_series[profit_series <= 0], nbinsx=25, name="Loss",
        marker_color="rgba(255,23,68,.7)",
    ))
    mean_val = float(profit_series.mean())
    fig.add_vline(x=mean_val, line_dash="dot", line_color="#ffd600", line_width=1.5,
                  annotation_text=f"μ ${mean_val:.1f}",
                  annotation_font_color="#ffd600", annotation_font_size=10)
    fig.update_layout(**PLOTLY_LAYOUT, height=300, barmode="overlay",
                      legend=dict(**_LEGEND, orientation="h", y=1.1, x=0))
    return fig


def _win_donut(profit_series, wr):
    wins   = int((profit_series > 0).sum())
    losses = int((profit_series <= 0).sum())
    fig = go.Figure(go.Pie(
        labels=["Wins", "Losses"], values=[wins, losses], hole=0.65,
        marker=dict(colors=["#00e676","#ff1744"], line=dict(color="#080c12", width=3)),
        textfont=dict(family="Space Mono", size=10),
        hovertemplate="<b>%{label}</b>: %{value} trades (%{percent})<extra></extra>",
    ))
    fig.add_annotation(
        text=f"<b>{wr:.0f}%</b><br>WIN", x=0.5, y=0.5,
        font=dict(size=17, color="#e8edf8", family="Space Mono"), showarrow=False,
    )
    fig.update_layout(**PLOTLY_LAYOUT, height=280, showlegend=True,
                      legend=dict(**_LEGEND, orientation="h", y=-0.12, x=0.18))
    return fig


def _monthly_bar(trades, profit_series):
    tmp = trades.copy()
    tmp["_profit"] = profit_series.values
    has_dt = isinstance(tmp.index, pd.DatetimeIndex)
    if not has_dt:
        try:
            tmp.index = pd.to_datetime(tmp.index)
            has_dt = True
        except Exception:
            pass
    if not has_dt:
        return None
    monthly = tmp["_profit"].resample("ME").sum()
    bar_colors = ["#00e676" if v >= 0 else "#ff1744" for v in monthly.values]
    fig = go.Figure()
    fig.add_hline(y=0, line_color="#2a3a5a", line_width=1)
    fig.add_trace(go.Bar(
        x=monthly.index.strftime("%b '%y"),
        y=monthly.values,
        marker_color=bar_colors,
        marker_line_width=0,
        hovertemplate="<b>%{x}</b><br>P&L: $%{y:,.2f}<extra></extra>",
    ))
    fig.update_layout(**PLOTLY_LAYOUT, height=280, showlegend=False)
    fig.update_xaxes(gridcolor="#1c2740", tickangle=-45, tickfont=dict(size=9))
    fig.update_yaxes(gridcolor="#1c2740", zerolinecolor="#2a3a5a", tickprefix="$")
    return fig


# ═══════════════════════════════════════════════════════════════════════════
#  MAIN
# ═══════════════════════════════════════════════════════════════════════════
def show_backtest():
    st.markdown(BACKTEST_CSS, unsafe_allow_html=True)

    # ── Guard ───────────────────────────────────────────────────────────────
    signals_df = st.session_state.get("signals_df")
    prices_df  = st.session_state.get("prices_df")
    if signals_df is None or prices_df is None:
        st.markdown('<div class="result-banner warn">⚠ &nbsp; No data found — please upload CSV files first.</div>', unsafe_allow_html=True)
        return

    # ══════════════════════════════════════════════════════════════════════
    # PARAMETER PANEL
    # ══════════════════════════════════════════════════════════════════════
    _section("⚙️ Strategy Parameters")

    st.markdown('<div class="param-panel"><div class="param-title">Risk / Reward Configuration</div>', unsafe_allow_html=True)

    default_sl = float(st.session_state.get("sl", 5.0))
    default_tp = float(st.session_state.get("tp", 10.0))

    pc1, pc2, pc3 = st.columns([2, 2, 1])
    with pc1:
        sl = st.slider("Stop Loss (USD)", min_value=0.5, max_value=20.0,
                       value=default_sl, step=0.5,
                       help="Maximum loss per trade in USD")
    with pc2:
        tp = st.slider("Take Profit (USD)", min_value=1.0, max_value=30.0,
                       value=default_tp, step=0.5,
                       help="Target profit per trade in USD")
    with pc3:
        rr = tp / sl if sl > 0 else 0
        st.markdown(
            _card("accent", "R:R Ratio", f"{rr:.1f}x",
                  f"SL ${sl:.1f}  TP ${tp:.1f}",
                  "OPTIMAL" if rr >= 2 else ("FAIR" if rr >= 1.5 else "LOW"),
                  "green" if rr >= 2 else ("blue" if rr >= 1.5 else "red")),
            unsafe_allow_html=True,
        )

    st.markdown("</div>", unsafe_allow_html=True)

    # ── Run button ──────────────────────────────────────────────────────────
    st.markdown('<div class="run-btn-wrap">', unsafe_allow_html=True)
    run_clicked = st.button("⚡  RUN BACKTEST", key="bt_run")
    st.markdown('</div>', unsafe_allow_html=True)

    if run_clicked:
        with st.spinner("Running backtest…"):
            try:
                from PipOpt import PipOpt
                pipopt = PipOpt(signals_df, prices_df,
                                stoploss_usd=sl, takeprofit_usd=tp)
                trades, metrics = pipopt.run_backtest()
                st.session_state.update({
                    "metrics": metrics, "trades": trades,
                    "sl": sl, "tp": tp, "data_loaded": True,
                })
            except Exception as e:
                st.error(f"Backtest failed: {e}")
                return

    # ── Check results exist ─────────────────────────────────────────────────
    metrics = st.session_state.get("metrics")
    trades  = st.session_state.get("trades")

    if metrics is None or trades is None or not isinstance(trades, pd.DataFrame) or trades.empty:
        st.markdown(
            '<div class="result-banner warn" style="margin-top:1rem">'
            '── Configure parameters above and hit RUN BACKTEST ──'
            '</div>',
            unsafe_allow_html=True,
        )
        return

    # ── Success banner ──────────────────────────────────────────────────────
    sl_used = st.session_state.get("sl", sl)
    tp_used = st.session_state.get("tp", tp)
    st.markdown(
        f'<div class="result-banner">✓ &nbsp; Backtest complete &nbsp;·&nbsp; '
        f'SL ${sl_used:.1f} &nbsp;·&nbsp; TP ${tp_used:.1f} &nbsp;·&nbsp; '
        f'{len(trades)} trades</div>',
        unsafe_allow_html=True,
    )

    # ── Extract series ──────────────────────────────────────────────────────
    profit_series = (
        pd.to_numeric(trades["profit"], errors="coerce").fillna(0)
        if "profit" in trades.columns
        else pd.Series([0] * len(trades), index=trades.index)
    )
    balance_series = (
        pd.to_numeric(trades["account_balance"], errors="coerce").ffill().fillna(0)
        if "account_balance" in trades.columns
        else None
    )

    pf  = _safe(metrics.get("ProfitFactor",    0))
    wr  = _safe(metrics.get("WinRate",         0)) * 100
    dd  = _safe(metrics.get("MaxDrawDown",     0))
    bal = _safe(metrics.get("FinalBalance",    0))
    sr  = _safe(metrics.get("SharpeRatio",     0))
    so  = _safe(metrics.get("SortinoRatio",    0))
    tot = int(_safe(metrics.get("TotalTrades", len(trades))))
    mw  = int(_safe(metrics.get("MaxRepeatedWin",  0)))
    ml  = int(_safe(metrics.get("MaxRepeatedLoss", 0)))
    lwr = _safe(metrics.get("LongTradesWinRate",  0)) * 100
    swr = _safe(metrics.get("ShortTradesWinRate", 0)) * 100

    avg_p = _safe(profit_series.mean())
    max_p = _safe(profit_series.max())
    min_p = _safe(profit_series.min())

    # ══════════════════════════════════════════════════════════════════════
    # ROW 1 — KPI CARDS
    # ══════════════════════════════════════════════════════════════════════
    _section("📊 Performance Overview")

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

    st.markdown("<div style='height:.55rem'></div>", unsafe_allow_html=True)

    c9, c10, c11, c12 = st.columns(4)
    c9.markdown( _card("accent", "Total Trades",    f"{tot}",       "Executed signals",     "BACKTEST",        "blue"),  unsafe_allow_html=True)
    c10.markdown(_card("green",  "Max Win Streak",  f"{mw}",        "Consecutive wins",     f"↑ {mw} IN A ROW","green"), unsafe_allow_html=True)
    c11.markdown(_card("red",    "Max Loss Streak", f"{ml}",        "Consecutive losses",   f"↓ {ml} IN A ROW","red"),   unsafe_allow_html=True)
    c12.markdown(_card("yellow", "Avg Trade P&L",   f"${avg_p:+.2f}","Per trade average",
                       *( ("POSITIVE","green") if avg_p >= 0 else ("NEGATIVE","red") )), unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════════════════════
    # ROW 2 — EQUITY CURVE + SCATTER
    # ══════════════════════════════════════════════════════════════════════
    _section("📈 Equity Analysis")
    colA, colB = st.columns([3, 2])

    with colA:
        st.markdown('<div class="chart-wrap"><div class="chart-title">⚡ Equity Curve with Drawdown Overlay</div>', unsafe_allow_html=True)
        if balance_series is not None:
            st.plotly_chart(_equity_chart(trades, balance_series, profit_series),
                            use_container_width=True, config={"displayModeBar": False})
        else:
            st.info("No account_balance column found in trades.")
        st.markdown("</div>", unsafe_allow_html=True)

    with colB:
        st.markdown('<div class="chart-wrap"><div class="chart-title">🔵 Trade P&L Scatter</div>', unsafe_allow_html=True)
        st.plotly_chart(_pnl_scatter(trades, profit_series),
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
        st.markdown('<div class="chart-wrap"><div class="chart-title">📊 Profit Distribution</div>', unsafe_allow_html=True)
        st.plotly_chart(_distribution_chart(profit_series),
                        use_container_width=True, config={"displayModeBar": False})
        st.markdown("</div>", unsafe_allow_html=True)

    with col3:
        st.markdown('<div class="chart-wrap"><div class="chart-title">📅 Monthly P&L</div>', unsafe_allow_html=True)
        fig_m = _monthly_bar(trades, profit_series)
        if fig_m:
            st.plotly_chart(fig_m, use_container_width=True, config={"displayModeBar": False})
        else:
            # fallback: rolling win rate
            rwr = (profit_series > 0).rolling(20, min_periods=1).mean() * 100
            fig_r = go.Figure()
            fig_r.add_hline(y=50, line_dash="dot", line_color="#2a3a5a")
            fig_r.add_trace(go.Scatter(
                x=trades.index, y=rwr, mode="lines",
                line=dict(color="#7c4dff", width=2),
                fill="tozeroy", fillcolor="rgba(124,77,255,.08)",
            ))
            fig_r.update_layout(**PLOTLY_LAYOUT, height=280, showlegend=False)
            fig_r.update_yaxes(ticksuffix="%", range=[0, 100])
            st.plotly_chart(fig_r, use_container_width=True, config={"displayModeBar": False})
        st.markdown("</div>", unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════════════════════
    # ROW 4 — STATS TABLE + EXPORT
    # ══════════════════════════════════════════════════════════════════════
    _section("📋 Full Results & Export")
    colS, colE = st.columns([2, 1])

    with colS:
        st.markdown('<div class="chart-wrap"><div class="chart-title">📋 Detailed Statistics</div>', unsafe_allow_html=True)

        stat_groups = [
            ("Final Balance",     f"${bal:,.2f}",   "green" if bal > 0 else "red"),
            ("Profit Factor",     f"{pf:.4f}",       "green" if pf >= 1 else "red"),
            ("Win Rate",          f"{wr:.2f}%",      "green" if wr >= 50 else "red"),
            ("Sharpe Ratio",      f"{sr:.4f}",       "green" if sr >= 1 else "red"),
            ("Sortino Ratio",     f"{so:.4f}",       "green" if so >= 1 else "red"),
            ("Max Drawdown",      f"${dd:,.2f}",     "red"),
            ("Total Trades",      f"{tot}",          ""),
            ("Long Win Rate",     f"{lwr:.2f}%",     "green" if lwr >= 50 else "red"),
            ("Short Win Rate",    f"{swr:.2f}%",     "green" if swr >= 50 else "red"),
            ("Max Win Streak",    f"{mw}",           "green"),
            ("Max Loss Streak",   f"{ml}",           "red"),
            ("Best Trade",        f"${max_p:+.2f}",  "green"),
            ("Worst Trade",       f"${min_p:+.2f}",  "red"),
            ("Avg Trade P&L",     f"${avg_p:+.2f}",  "green" if avg_p >= 0 else "red"),
            ("Stop Loss Used",    f"${sl_used:.2f}", ""),
            ("Take Profit Used",  f"${tp_used:.2f}", ""),
        ]

        rows_html = "".join(
            f'<div class="stat-row">'
            f'<span class="stat-key">{k}</span>'
            f'<span class="stat-val {cls}">{v}</span>'
            f'</div>'
            for k, v, cls in stat_groups
        )
        st.markdown(rows_html, unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

    with colE:
        st.markdown('<div class="chart-wrap"><div class="chart-title">📥 Export Report</div>', unsafe_allow_html=True)

        # R:R summary card inside export panel
        rr_used = tp_used / sl_used if sl_used > 0 else 0
        st.markdown(
            _card("purple", "Parameters Used",
                  f"{rr_used:.1f}x R:R",
                  f"SL ${sl_used:.1f}  ·  TP ${tp_used:.1f}",
                  "CONFIG", "blue"),
            unsafe_allow_html=True,
        )

        st.markdown("<div style='height:.75rem'></div>", unsafe_allow_html=True)

        # PDF download
        try:
            from utils import generate_pdf_report
            pdf = generate_pdf_report(metrics, sl_used, tp_used)
            st.download_button(
                "⬇  Download PDF Report",
                pdf,
                file_name="pipopt_report.pdf",
                mime="application/pdf",
                use_container_width=True,
            )
        except Exception as e:
            st.markdown(
                f'<div style="font-family:Space Mono,monospace;font-size:.7rem;'
                f'color:var(--sub);padding:.5rem 0">PDF export unavailable: {e}</div>',
                unsafe_allow_html=True,
            )

        st.markdown("<div style='height:.75rem'></div>", unsafe_allow_html=True)

        # CSV download of trades
        csv = trades.to_csv(index=True).encode("utf-8")
        st.download_button(
            "⬇  Download Trades CSV",
            csv,
            file_name="pipopt_trades.csv",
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
            st.query_params["nav"] = "dashboard"
            st.session_state.page  = "dashboard"; st.rerun()
    with a2:
        if st.button("🧬  Optimise"):
            st.query_params["nav"] = "optimization"
            st.session_state.page  = "optimization"; st.rerun()
    with a3:
        if st.button("📉  Charts"):
            st.query_params["nav"] = "charts"
            st.session_state.page  = "charts"; st.rerun()
    with a4:
        if st.button("⏱️  Hours"):
            st.query_params["nav"] = "hours"
            st.session_state.page  = "hours"; st.rerun()

    st.markdown("<div style='height:3rem'></div>", unsafe_allow_html=True)