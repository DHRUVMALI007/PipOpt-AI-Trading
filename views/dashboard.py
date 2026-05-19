import streamlit as st
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd

# ═══════════════════════════════════════════════════════════════════════════
# SHARED PLOTLY THEME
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
    hoverlabel=dict(
        bgcolor="#0d1320",
        bordercolor="#1c2740",
        font_color="#e8edf8",
    ),
)

_LEGEND = dict(
    bgcolor="rgba(0,0,0,0)",
    bordercolor="#1c2740",
)

DASHBOARD_CSS = """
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
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 2px;
}
.metric-card.accent::before  { background: var(--accent); }
.metric-card.green::before   { background: var(--green); }
.metric-card.red::before     { background: var(--red); }
.metric-card.yellow::before  { background: var(--yellow); }
.metric-card.purple::before  { background: var(--purple); }

.metric-label {
    font-size: .68rem;
    font-family: 'Space Mono', monospace;
    letter-spacing: .11em;
    text-transform: uppercase;
    color: var(--sub);
    margin-bottom: .55rem;
}
.metric-value {
    font-size: 1.9rem;
    font-weight: 800;
    line-height: 1;
    color: var(--text);
}
.metric-sub {
    font-size: .72rem;
    font-family: 'Space Mono', monospace;
    color: var(--sub);
    margin-top: .35rem;
}
.metric-badge {
    display: inline-block;
    font-size: .62rem;
    font-family: 'Space Mono', monospace;
    padding: .14rem .45rem;
    border-radius: 4px;
    margin-top: .45rem;
}
.badge-green { background: rgba(0,230,118,.15); color: var(--green); }
.badge-red   { background: rgba(255,23,68,.15);  color: var(--red); }
.badge-blue  { background: rgba(0,229,255,.1);   color: var(--accent); }

.chart-wrap {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 0.9rem 0.95rem 0.75rem 0.95rem;
    box-shadow: 0 0 0 1px var(--border), 0 8px 32px rgba(0,0,0,.5);
    margin-bottom: .45rem;
}
.chart-title {
    font-size: .72rem;
    font-weight: 700;
    letter-spacing: .04em;
    color: var(--text);
    margin-bottom: .55rem;
    line-height: 1.2;
}

.dash-section {
    font-size: .66rem;
    font-family: 'Space Mono', monospace;
    letter-spacing: .13em;
    text-transform: uppercase;
    color: var(--sub);
    margin: 1.55rem 0 .65rem;
    padding-bottom: .42rem;
    border-bottom: 1px solid var(--border);
}

.insight-card {
    background: linear-gradient(135deg, #0d1a2d 0%, #0a1225 100%);
    border: 1px solid var(--border);
    border-left: 3px solid var(--accent);
    border-radius: 12px;
    padding: 1rem 1.05rem;
    font-family: 'Space Mono', monospace;
    font-size: .76rem;
    line-height: 1.6;
    color: var(--text);
    min-height: 100%;
}
.insight-row {
    display: flex;
    align-items: flex-start;
    gap: .65rem;
    margin-bottom: .38rem;
    padding-bottom: .38rem;
    border-bottom: 1px solid rgba(28,39,64,.6);
}
.insight-row:last-child { border-bottom: none; margin-bottom: 0; padding-bottom: 0; }
.insight-icon { font-size: 1rem; flex-shrink: 0; margin-top: .03rem; }
.insight-text { color: var(--sub); }
.insight-text strong { color: var(--text); }

.stat-row {
    display: flex;
    justify-content: space-between;
    gap: .75rem;
    padding: .38rem 0;
    border-bottom: 1px solid var(--border);
    font-family: 'Space Mono', monospace;
    font-size: .74rem;
}
.stat-row:last-child { border-bottom: none; }
.stat-key { color: var(--sub); }
.stat-val { color: var(--text); font-weight: 700; text-align: right; }

[data-testid="stMetric"] { display: none; }
</style>
"""

def _card(color, label, value, sub="", badge="", badge_type="blue"):
    badge_html = (
        f'<div class="metric-badge badge-{badge_type}">{badge}</div>' if badge else ""
    )
    return f"""
    <div class="metric-card {color}">
        <div class="metric-label">{label}</div>
        <div class="metric-value">{value}</div>
        <div class="metric-sub">{sub}</div>
        {badge_html}
    </div>
    """

def _section(title):
    st.markdown(f'<div class="dash-section">{title}</div>', unsafe_allow_html=True)

def _safe_num(v, default=0.0):
    try:
        if v is None:
            return default
        if pd.isna(v):
            return default
        return float(v)
    except Exception:
        return default

def _extract_trade_dates(df: pd.DataFrame):
    """
    Try to find a datetime source for monthly charts.
    Priority:
    1. Datetime index
    2. Common date/time columns
    """
    if df is None or df.empty:
        return None

    if isinstance(df.index, pd.DatetimeIndex):
        return pd.Series(df.index, index=df.index)

    candidate_cols = [
        "exit_time", "close_time", "trade_time", "timestamp", "datetime",
        "date", "time", "entry_time", "open_time"
    ]

    for col in candidate_cols:
        if col in df.columns:
            converted = pd.to_datetime(df[col], errors="coerce")
            if converted.notna().sum() > 0:
                return converted

    return None

def show_dashboard():
    st.markdown(DASHBOARD_CSS, unsafe_allow_html=True)

    signals_df = st.session_state.get("signals_df")
    prices_df = st.session_state.get("prices_df")

    if signals_df is None or prices_df is None:
        st.error("No uploaded data found. Please upload data first.")
        return

    if st.session_state.get("metrics") is None or st.session_state.get("trades") is None:
        try:
            from PipOpt import PipOpt
            with st.spinner("Initialising engine…"):
                pipopt = PipOpt(signals_df, prices_df, stoploss_usd=5.0, takeprofit_usd=10.0)
                trades, metrics = pipopt.run_backtest()

            st.session_state["metrics"] = metrics
            st.session_state["trades"] = trades
            st.session_state["data_loaded"] = True
        except Exception as e:
            st.error(f"Backtest error in dashboard: {e}")
            return

    metrics = st.session_state.get("metrics")
    trades = st.session_state.get("trades")

    if metrics is None or trades is None:
        st.error("Missing metrics or trades data.")
        return

    if not isinstance(trades, pd.DataFrame) or trades.empty:
        st.warning("Trades data is empty.")
        return

    pf = _safe_num(metrics.get("ProfitFactor", 0))
    wr = _safe_num(metrics.get("WinRate", 0)) * 100
    dd = _safe_num(metrics.get("MaxDrawDown", 0))
    bal = _safe_num(metrics.get("FinalBalance", 0))
    sr = _safe_num(metrics.get("SharpeRatio", 0))
    tot = int(_safe_num(metrics.get("TotalTrades", len(trades)), len(trades)))
    mw = int(_safe_num(metrics.get("MaxRepeatedWin", 0)))
    ml = int(_safe_num(metrics.get("MaxRepeatedLoss", 0)))

    if "profit" in trades.columns:
        profit_series = pd.to_numeric(trades["profit"], errors="coerce").fillna(0)
    else:
        profit_series = pd.Series([0] * len(trades), index=trades.index)

    if "account_balance" in trades.columns:
        balance_series = pd.to_numeric(trades["account_balance"], errors="coerce").ffill()
        balance_series = balance_series.fillna(0)
    else:
        balance_series = None

    avg_p = _safe_num(profit_series.mean())
    max_p = _safe_num(profit_series.max())
    min_p = _safe_num(profit_series.min())

    def _badge(val, hi, lo, hi_lbl, mid_lbl, lo_lbl):
        if val >= hi:
            return hi_lbl, "green"
        if val >= lo:
            return mid_lbl, "blue"
        return lo_lbl, "red"

    balance_badge = ("↑ GROWTH", "green") if bal > 0 else ("↓ FLAT", "red")
    pf_badge = _badge(pf, 1.5, 1.0, "↑ STRONG", "→ NEUTRAL", "↓ WEAK")
    wr_badge = _badge(wr, 60, 40, "↑ HIGH", "→ MID", "↓ LOW")
    dd_badge = ("LOW RISK", "green") if dd < 100 else ("HIGH RISK", "red")
    sr_badge = _badge(sr, 1.0, 0.0, "EXCELLENT", "FAIR", "POOR")

    _section("📊 Performance Overview")

    c1, c2, c3, c4 = st.columns(4)
    c1.markdown(_card("accent", "Final Balance", f"${bal:,.2f}", "Net result", *balance_badge), unsafe_allow_html=True)
    c2.markdown(_card("green", "Profit Factor", f"{pf:.2f}x", "Gross profit / loss", *pf_badge), unsafe_allow_html=True)
    c3.markdown(_card("yellow", "Win Rate", f"{wr:.1f}%", f"{tot} total trades", *wr_badge), unsafe_allow_html=True)
    c4.markdown(_card("purple", "Sharpe Ratio", f"{sr:.2f}", "Risk-adjusted return", *sr_badge), unsafe_allow_html=True)

    st.markdown("<div style='height:.55rem'></div>", unsafe_allow_html=True)

    c5, c6, c7, c8 = st.columns(4)
    c5.markdown(_card("red", "Max Drawdown", f"${dd:,.2f}", "Peak-to-trough", *dd_badge), unsafe_allow_html=True)
    c6.markdown(_card("accent", "Total Trades", f"{tot}", "Executed signals", "BACKTEST", "blue"), unsafe_allow_html=True)
    c7.markdown(_card("green", "Max Win Streak", f"{mw}", "Consecutive wins", f"↑ {mw} IN A ROW", "green"), unsafe_allow_html=True)
    c8.markdown(_card("red", "Max Loss Streak", f"{ml}", "Consecutive losses", f"↓ {ml} IN A ROW", "red"), unsafe_allow_html=True)

    _section("📈 Equity & Returns")
    colA, colB = st.columns([3, 2])

    with colA:
        st.markdown('<div class="chart-wrap"><div class="chart-title">⚡ Equity Curve with Drawdown Overlay</div>', unsafe_allow_html=True)

        if balance_series is not None and len(balance_series) > 0:
            peak = balance_series.cummax()
            drawdown = balance_series - peak

            fig = make_subplots(
                rows=2,
                cols=1,
                shared_xaxes=True,
                row_heights=[0.72, 0.28],
                vertical_spacing=0.05
            )

            fig.add_trace(
                go.Scatter(
                    x=trades.index,
                    y=balance_series,
                    mode="lines",
                    name="Balance",
                    line=dict(color="#00e5ff", width=2),
                    fill="tozeroy",
                    fillcolor="rgba(0,229,255,.05)",
                ),
                row=1,
                col=1,
            )

            fig.add_trace(
                go.Scatter(
                    x=trades.index,
                    y=drawdown,
                    mode="lines",
                    name="Drawdown",
                    line=dict(color="#ff1744", width=1.5),
                    fill="tozeroy",
                    fillcolor="rgba(255,23,68,.08)",
                ),
                row=2,
                col=1,
            )

            fig.update_layout(
                **PLOTLY_LAYOUT,
                height=400,
                legend=dict(**_LEGEND, orientation="h", y=1.04, x=0)
            )
            fig.update_yaxes(tickprefix="$", row=1, col=1)
            fig.update_yaxes(tickprefix="$", row=2, col=1)
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
        else:
            st.info("Equity curve needs 'account_balance' column in trades.")

        st.markdown("</div>", unsafe_allow_html=True)

    with colB:
        st.markdown('<div class="chart-wrap"><div class="chart-title">📉 Rolling Win Rate (20-trade)</div>', unsafe_allow_html=True)

        rolling_wr = (profit_series > 0).rolling(20, min_periods=1).mean() * 100

        fig5 = go.Figure()
        fig5.add_hline(y=50, line_dash="dot", line_color="#2a3a5a")
        fig5.add_trace(
            go.Scatter(
                x=trades.index,
                y=rolling_wr,
                mode="lines",
                line=dict(color="#7c4dff", width=2),
                fill="tozeroy",
                fillcolor="rgba(124,77,255,.08)",
                hovertemplate="%{y:.1f}%<extra></extra>",
                name="Rolling WR",
            )
        )
        fig5.update_layout(**PLOTLY_LAYOUT, height=280, showlegend=False)
        fig5.update_yaxes(ticksuffix="%", range=[0, 100])
        st.plotly_chart(fig5, use_container_width=True, config={"displayModeBar": False})

        st.markdown("</div>", unsafe_allow_html=True)

   
    _section("📊 Trade Analytics")
    col1, col2 = st.columns(2)

    with col1:
        st.markdown('<div class="chart-wrap"><div class="chart-title">🎯 Win / Loss Breakdown</div>', unsafe_allow_html=True)

        wins = int((profit_series > 0).sum())
        losses = int((profit_series <= 0).sum())

        fig3 = go.Figure(
            go.Pie(
                labels=["Wins", "Losses"],
                values=[wins, losses],
                hole=0.65,
                marker=dict(
                    colors=["#00e676", "#ff1744"],
                    line=dict(color="#080c12", width=3)
                ),
                textfont=dict(family="Space Mono", size=10),
                hovertemplate="<b>%{label}</b>: %{value} trades (%{percent})<extra></extra>",
            )
        )
        fig3.add_annotation(
            text=f"<b>{wr:.0f}%</b><br>WIN",
            x=0.5,
            y=0.5,
            font=dict(size=17, color="#e8edf8", family="Space Mono"),
            showarrow=False,
        )
        fig3.update_layout(
            **PLOTLY_LAYOUT,
            height=280,
            showlegend=True,
            legend=dict(**_LEGEND, orientation="h", y=-0.12, x=0.18)
        )
        st.plotly_chart(fig3, use_container_width=True, config={"displayModeBar": False})

        st.markdown("</div>", unsafe_allow_html=True)

    with col2:
        st.markdown('<div class="chart-wrap"><div class="chart-title">📊 Profit Distribution</div>', unsafe_allow_html=True)

        fig4 = go.Figure()
        fig4.add_trace(go.Histogram(
            x=profit_series[profit_series > 0],
            nbinsx=25,
            name="Profit",
            marker_color="rgba(0,230,118,.7)"
        ))
        fig4.add_trace(go.Histogram(
            x=profit_series[profit_series <= 0],
            nbinsx=25,
            name="Loss",
            marker_color="rgba(255,23,68,.7)"
        ))
        fig4.add_vline(
            x=float(profit_series.mean()),
            line_dash="dot",
            line_color="#ffd600",
            line_width=1.5,
            annotation_text=f"μ ${profit_series.mean():.1f}",
            annotation_font_color="#ffd600",
            annotation_font_size=10,
        )
        fig4.update_layout(
            **PLOTLY_LAYOUT,
            height=280,
            barmode="overlay",
            legend=dict(**_LEGEND, orientation="h", y=1.1, x=0)
        )
        st.plotly_chart(fig4, use_container_width=True, config={"displayModeBar": False})

        st.markdown("</div>", unsafe_allow_html=True)

    _section("📐 Deep Dive")
    col4, col5 = st.columns([3, 2])

    with col4:
        st.markdown('<div class="chart-wrap"><div class="chart-title">💹 Cumulative P&L vs Drawdown</div>', unsafe_allow_html=True)

        if balance_series is not None and len(balance_series) > 0:
            cum_pnl = profit_series.cumsum()
            peak2 = balance_series.cummax()
            dd2 = balance_series - peak2

            fig6 = make_subplots(specs=[[{"secondary_y": True}]])
            fig6.add_trace(
                go.Scatter(
                    x=trades.index,
                    y=cum_pnl,
                    mode="lines",
                    name="Cum P&L",
                    line=dict(color="#00e5ff", width=2)
                ),
                secondary_y=False
            )
            fig6.add_trace(
                go.Scatter(
                    x=trades.index,
                    y=dd2,
                    mode="lines",
                    name="Drawdown",
                    line=dict(color="#ff1744", width=1.5, dash="dot")
                ),
                secondary_y=True
            )
            fig6.update_layout(
                **PLOTLY_LAYOUT,
                height=300,
                legend=dict(**_LEGEND, orientation="h", y=1.08, x=0)
            )
            fig6.update_yaxes(tickprefix="$", secondary_y=False)
            fig6.update_yaxes(tickprefix="$", secondary_y=True)
            st.plotly_chart(fig6, use_container_width=True, config={"displayModeBar": False})
        else:
            st.info("Deep Dive chart needs 'account_balance' column in trades.")

        st.markdown("</div>", unsafe_allow_html=True)

    with col5:
        st.markdown('<div class="chart-wrap"><div class="chart-title">🔵 Trade P&L Scatter</div>', unsafe_allow_html=True)

        y_vals = profit_series.tolist()
        colors = ["#00e676" if v > 0 else "#ff1744" for v in y_vals]

        fig7 = go.Figure()
        fig7.add_hline(y=0, line_color="#2a3a5a", line_width=1)
        fig7.add_trace(
            go.Scatter(
                x=list(range(len(trades))),
                y=y_vals,
                mode="markers",
                marker=dict(color=colors, size=6, opacity=0.75),
                hovertemplate="Trade #%{x}<br>P&L: $%{y:.2f}<extra></extra>",
                name="Trades",
            )
        )
        fig7.update_layout(**PLOTLY_LAYOUT, height=300, showlegend=False)
        fig7.update_yaxes(tickprefix="$")
        st.plotly_chart(fig7, use_container_width=True, config={"displayModeBar": False})

        st.markdown("</div>", unsafe_allow_html=True)


    a1, a2, a3, a4 = st.columns(4)

    with a1:
        if st.button("🔁  Run Backtest"):
            st.session_state.page = "backtest"
            st.rerun()

    with a2:
        if st.button("🧬  Optimise Strategy"):
            st.session_state.page = "optimization"
            st.rerun()

    with a3:
        if st.button("📉  Live Charts"):
            st.session_state.page = "charts"
            st.rerun()

    with a4:
        if st.button("⏱️  Trading Hours"):
            st.session_state.page = "hours"
            st.rerun()

    st.markdown("<div style='height:2rem'></div>", unsafe_allow_html=True)