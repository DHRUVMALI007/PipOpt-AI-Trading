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
#  CSS
# ═══════════════════════════════════════════════════════════════════════════
CHARTS_CSS = """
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

/* ── CONTROL PANEL ── */
.ctrl-panel {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 1.2rem 1.5rem 1rem;
    box-shadow: 0 8px 32px rgba(0,0,0,.4);
    position: relative; overflow: hidden; margin-bottom: 1rem;
}
.ctrl-panel::before {
    content: ''; position: absolute;
    top: 0; left: 0; right: 0; height: 2px;
    background: linear-gradient(90deg, var(--accent), var(--green));
}
.ctrl-title {
    font-size: .72rem; font-family: 'Space Mono', monospace;
    letter-spacing: .12em; text-transform: uppercase;
    color: var(--sub); margin-bottom: 1rem;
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

/* ── DATA TABLE ── */
.stat-row {
    display: flex; justify-content: space-between; gap: .75rem;
    padding: .42rem 0; border-bottom: 1px solid var(--border);
    font-family: 'Space Mono', monospace; font-size: .74rem;
}
.stat-row:last-child { border-bottom: none; }
.stat-key { color: var(--sub); }
.stat-val { color: var(--text); font-weight: 700; text-align: right; }
.stat-val.green  { color: var(--green); }
.stat-val.red    { color: var(--red); }
.stat-val.yellow { color: var(--yellow); }

/* ── TABS ── */
[data-testid="stTabs"] [role="tablist"] {
    border-bottom: 1px solid var(--border) !important;
    gap: 2px;
}
[data-testid="stTabs"] button[role="tab"] {
    font-family: 'Space Mono', monospace !important;
    font-size: .7rem !important; color: var(--sub) !important;
    letter-spacing: .08em !important; text-transform: uppercase !important;
    padding: .45rem 1.1rem !important;
    border-radius: 0 !important; border: none !important;
    border-bottom: 2px solid transparent !important;
    background: transparent !important;
}
[data-testid="stTabs"] button[role="tab"][aria-selected="true"] {
    color: var(--accent) !important;
    border-bottom-color: var(--accent) !important;
}

/* ── CHECKBOX ── */
[data-testid="stCheckbox"] label {
    font-family: 'Space Mono', monospace !important;
    font-size: .72rem !important; color: var(--sub) !important;
    letter-spacing: .05em !important;
}

/* ── SELECTBOX ── */
[data-testid="stSelectbox"] label {
    font-family: 'Space Mono', monospace !important;
    font-size: .72rem !important; color: var(--sub) !important;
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
    border-color: var(--accent) !important; color: var(--accent) !important;
    background: rgba(0,229,255,.06) !important;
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

def _try_datetime(df, col):
    """Safely parse a column to datetime, return None if fails."""
    try:
        return pd.to_datetime(df[col], errors="coerce")
    except Exception:
        return None

def _find_time_col(df):
    """Find the best datetime column in a dataframe."""
    for c in ["time", "timestamp", "datetime", "date", "open_time", "close_time"]:
        if c in df.columns:
            parsed = _try_datetime(df, c)
            if parsed is not None and parsed.notna().sum() > 0:
                return c, parsed
    if isinstance(df.index, pd.DatetimeIndex):
        return "__index__", pd.Series(df.index, index=df.index)
    return None, None

def _find_signal_col(df):
    """Find signal direction column."""
    for c in ["signal_type", "signal", "direction", "side", "type", "action"]:
        if c in df.columns:
            return c
    return None

def _ohlcv_cols(df):
    """Return (open, high, low, close, volume) column names if available."""
    mapping = {}
    for target, candidates in {
        "open":   ["open", "Open", "OPEN", "o"],
        "high":   ["high", "High", "HIGH", "h"],
        "low":    ["low",  "Low",  "LOW",  "l"],
        "close":  ["close","Close","CLOSE","c","price"],
        "volume": ["volume","Volume","VOLUME","vol","v"],
    }.items():
        for c in candidates:
            if c in df.columns:
                mapping[target] = c
                break
    return mapping


# ═══════════════════════════════════════════════════════════════════════════
#  CHART BUILDERS
# ═══════════════════════════════════════════════════════════════════════════
def _candlestick_chart(prices, signals, show_buy, show_sell,
                       time_col, ohlcv, sig_time_col, sig_times, sig_col):
    """Main candlestick + signals chart."""
    has_ohlc = all(k in ohlcv for k in ["open", "high", "low", "close"])

    if has_ohlc:
        fig = make_subplots(
            rows=2, cols=1, shared_xaxes=True,
            row_heights=[0.78, 0.22], vertical_spacing=0.04,
        )
        # Candlestick
        x_vals = prices[time_col] if time_col != "__index__" else prices.index
        fig.add_trace(go.Candlestick(
            x=x_vals,
            open=prices[ohlcv["open"]],
            high=prices[ohlcv["high"]],
            low=prices[ohlcv["low"]],
            close=prices[ohlcv["close"]],
            name="Price",
            increasing=dict(line=dict(color="#00e676"), fillcolor="rgba(0,230,118,.6)"),
            decreasing=dict(line=dict(color="#ff1744"), fillcolor="rgba(255,23,68,.6)"),
        ), row=1, col=1)

        # Volume bars
        if "volume" in ohlcv:
            close_vals = prices[ohlcv["close"]].tolist()
            open_vals  = prices[ohlcv["open"]].tolist()
            vol_colors = [
                "rgba(0,230,118,.4)" if c >= o else "rgba(255,23,68,.4)"
                for c, o in zip(close_vals, open_vals)
            ]
            fig.add_trace(go.Bar(
                x=x_vals, y=prices[ohlcv["volume"]],
                name="Volume", marker_color=vol_colors, marker_line_width=0,
            ), row=2, col=1)
            fig.update_yaxes(title_text="Volume", row=2, col=1,
                             gridcolor="#1c2740", tickfont=dict(size=9))
    else:
        # Fallback: line chart on close
        fig = go.Figure()
        x_vals = prices[time_col] if time_col != "__index__" else prices.index
        if "close" in ohlcv:
            fig.add_trace(go.Scatter(
                x=x_vals, y=prices[ohlcv["close"]],
                mode="lines", name="Price",
                line=dict(color="#00e5ff", width=1.5),
                fill="tozeroy", fillcolor="rgba(0,229,255,.04)",
            ))

    # ── Signal overlays ──────────────────────────────────────────────────
    if signals is not None and sig_time_col is not None and sig_col is not None:
        close_col = ohlcv.get("close")
        price_x   = prices[time_col] if time_col != "__index__" else prices.index

        # Build a price lookup (rounded timestamps)
        if close_col:
            price_map = dict(zip(
                pd.to_datetime(price_x).astype("int64"),
                prices[close_col].values
            ))

        def _get_price(ts):
            if not close_col:
                return None
            key = pd.Timestamp(ts).value
            # find nearest
            nearest = min(price_map.keys(), key=lambda k: abs(k - key), default=None)
            return price_map.get(nearest) if nearest is not None else None

        sig_vals = signals[sig_col].astype(str).str.upper()

        if show_buy:
            buy_mask = sig_vals.isin(["BUY", "LONG", "1", "1.0"])
            buy_sigs = signals[buy_mask]
            buy_times = sig_times[buy_mask]
            buy_prices = [_get_price(t) for t in buy_times]

            trace_kwargs = dict(
                x=buy_times, y=buy_prices, mode="markers",
                marker=dict(color="#00e676", size=10, symbol="triangle-up",
                            line=dict(color="#080c12", width=1)),
                name="BUY", hovertemplate="BUY<br>%{x}<br>$%{y:.5f}<extra></extra>",
            )
            if has_ohlc:
                fig.add_trace(go.Scatter(**trace_kwargs), row=1, col=1)
            else:
                fig.add_trace(go.Scatter(**trace_kwargs))

        if show_sell:
            sell_mask = sig_vals.isin(["SELL", "SHORT", "-1", "-1.0", "0", "0.0"])
            sell_sigs = signals[sell_mask]
            sell_times = sig_times[sell_mask]
            sell_prices = [_get_price(t) for t in sell_times]

            trace_kwargs = dict(
                x=sell_times, y=sell_prices, mode="markers",
                marker=dict(color="#ff1744", size=10, symbol="triangle-down",
                            line=dict(color="#080c12", width=1)),
                name="SELL", hovertemplate="SELL<br>%{x}<br>$%{y:.5f}<extra></extra>",
            )
            if has_ohlc:
                fig.add_trace(go.Scatter(**trace_kwargs), row=1, col=1)
            else:
                fig.add_trace(go.Scatter(**trace_kwargs))

    # Layout
    layout_extra = dict(height=560, legend=dict(**_LEGEND, orientation="h", y=1.04, x=0))
    if has_ohlc:
        fig.update_layout(**PLOTLY_LAYOUT, **layout_extra, xaxis_rangeslider_visible=False)
        fig.update_yaxes(tickprefix="$", row=1, col=1, gridcolor="#1c2740", zerolinecolor="#1c2740")
    else:
        fig.update_layout(**PLOTLY_LAYOUT, **layout_extra)
        fig.update_yaxes(tickprefix="$")

    return fig


def _price_line_chart(prices, time_col, ohlcv):
    """Multi-line OHLC comparison or single close line."""
    fig = go.Figure()
    x_vals = prices[time_col] if time_col != "__index__" else prices.index

    colors = {"open": "#6b7fa8", "high": "#00e676", "low": "#ff1744", "close": "#00e5ff"}
    for key, color in colors.items():
        if key in ohlcv:
            fig.add_trace(go.Scatter(
                x=x_vals, y=prices[ohlcv[key]],
                mode="lines", name=key.upper(),
                line=dict(color=color, width=1.5 if key == "close" else 1),
                opacity=1 if key == "close" else 0.6,
            ))

    fig.update_layout(**PLOTLY_LAYOUT, height=360,
                      legend=dict(**_LEGEND, orientation="h", y=1.06, x=0))
    fig.update_yaxes(tickprefix="$")
    return fig


def _signal_distribution(signals, sig_col):
    """Bar chart of signal type distribution."""
    counts = signals[sig_col].astype(str).str.upper().value_counts()
    colors = []
    for lbl in counts.index:
        if lbl in ["BUY", "LONG", "1", "1.0"]:
            colors.append("#00e676")
        elif lbl in ["SELL", "SHORT", "-1", "-1.0", "0"]:
            colors.append("#ff1744")
        else:
            colors.append("#6b7fa8")

    fig = go.Figure(go.Bar(
        x=counts.index.tolist(), y=counts.values.tolist(),
        marker_color=colors, marker_line_width=0,
        hovertemplate="<b>%{x}</b><br>Count: %{y}<extra></extra>",
    ))
    fig.update_layout(**PLOTLY_LAYOUT, height=280, showlegend=False)
    fig.update_xaxes(gridcolor="#1c2740")
    fig.update_yaxes(gridcolor="#1c2740")
    return fig


def _signal_timeline(signals, sig_times, sig_col):
    """Signal markers along a timeline."""
    sig_vals = signals[sig_col].astype(str).str.upper()
    buy_mask  = sig_vals.isin(["BUY", "LONG", "1", "1.0"])
    sell_mask = sig_vals.isin(["SELL", "SHORT", "-1", "-1.0", "0"])

    fig = go.Figure()
    if buy_mask.any():
        fig.add_trace(go.Scatter(
            x=sig_times[buy_mask], y=[1]*buy_mask.sum(),
            mode="markers", name="BUY",
            marker=dict(color="#00e676", size=8, symbol="triangle-up"),
            hovertemplate="BUY<br>%{x}<extra></extra>",
        ))
    if sell_mask.any():
        fig.add_trace(go.Scatter(
            x=sig_times[sell_mask], y=[-1]*sell_mask.sum(),
            mode="markers", name="SELL",
            marker=dict(color="#ff1744", size=8, symbol="triangle-down"),
            hovertemplate="SELL<br>%{x}<extra></extra>",
        ))

    fig.add_hline(y=0, line_color="#2a3a5a", line_width=1)
    fig.update_layout(**PLOTLY_LAYOUT, height=200, showlegend=True,
                      legend=dict(**_LEGEND, orientation="h", y=1.1, x=0))
    fig.update_yaxes(showticklabels=False, gridcolor="rgba(0,0,0,0)")
    return fig


def _raw_data_preview(df, title, max_rows=200):
    """Styled dataframe preview inside chart-wrap."""
    st.markdown(f'<div class="chart-wrap"><div class="chart-title">{title}</div>', unsafe_allow_html=True)
    st.dataframe(
        df.head(max_rows),
        use_container_width=True,
        height=280,
    )
    st.markdown(
        f'<div style="font-family:Space Mono,monospace;font-size:.65rem;'
        f'color:var(--sub);padding:.3rem 0">Showing first {min(max_rows, len(df))} of {len(df):,} rows</div>',
        unsafe_allow_html=True,
    )
    st.markdown("</div>", unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════════════
#  MAIN
# ═══════════════════════════════════════════════════════════════════════════
def show_charts():
    st.markdown(CHARTS_CSS, unsafe_allow_html=True)

    # ── Guard ───────────────────────────────────────────────────────────────
    _s1 = st.session_state.get("signals_df")
    _s2 = st.session_state.get("signals")
    signals = _s1 if _s1 is not None else _s2

    _p1 = st.session_state.get("prices_df")
    _p2 = st.session_state.get("prices")
    prices = _p1 if _p1 is not None else _p2

    if signals is None or prices is None:
        st.markdown('<div class="result-banner warn">⚠ &nbsp; No data found — please upload CSV files first.</div>', unsafe_allow_html=True)
        return

    # ── Parse time & structure ──────────────────────────────────────────────
    prices  = prices.copy()
    signals = signals.copy()

    price_time_col, price_times   = _find_time_col(prices)
    sig_time_col,   sig_times     = _find_time_col(signals)
    sig_col = _find_signal_col(signals)
    ohlcv   = _ohlcv_cols(prices)

    if price_time_col and price_time_col != "__index__":
        prices[price_time_col] = price_times
    if sig_time_col and sig_time_col != "__index__":
        signals[sig_time_col] = sig_times

    has_ohlc    = all(k in ohlcv for k in ["open", "high", "low", "close"])
    has_signals = sig_time_col is not None and sig_col is not None

    # ══════════════════════════════════════════════════════════════════════
    # SUMMARY CARDS
    # ══════════════════════════════════════════════════════════════════════
    _section("📊 Dataset Overview")

    total_sigs = len(signals)
    if has_signals:
        sig_vals  = signals[sig_col].astype(str).str.upper()
        buy_count  = int(sig_vals.isin(["BUY", "LONG", "1", "1.0"]).sum())
        sell_count = int(sig_vals.isin(["SELL", "SHORT", "-1", "-1.0", "0"]).sum())
    else:
        buy_count = sell_count = 0

    close_col = ohlcv.get("close")
    if close_col and len(prices) > 0:
        latest_price = _safe(prices[close_col].iloc[-1])
        first_price  = _safe(prices[close_col].iloc[0])
        price_chg    = latest_price - first_price
        price_chg_pct = (price_chg / first_price * 100) if first_price != 0 else 0
    else:
        latest_price = price_chg = price_chg_pct = 0

    c1, c2, c3, c4, c5 = st.columns(5)
    c1.markdown(_card("accent", "Price Rows",     f"{len(prices):,}",   f"{len(prices.columns)} columns",     "PRICES", "blue"),   unsafe_allow_html=True)
    c2.markdown(_card("purple", "Signal Rows",    f"{total_sigs:,}",    f"{len(signals.columns)} columns",    "SIGNALS","blue"),   unsafe_allow_html=True)
    c3.markdown(_card("green",  "BUY Signals",    f"{buy_count:,}",     f"{buy_count/total_sigs*100:.1f}% of total" if total_sigs else "—", "↑ LONG", "green"), unsafe_allow_html=True)
    c4.markdown(_card("red",    "SELL Signals",   f"{sell_count:,}",    f"{sell_count/total_sigs*100:.1f}% of total" if total_sigs else "—","↓ SHORT","red"),   unsafe_allow_html=True)
    c5.markdown(_card(
        "yellow" if price_chg >= 0 else "red",
        "Latest Price",
        f"${latest_price:.5f}" if latest_price < 10 else f"${latest_price:,.2f}",
        f"{'↑' if price_chg >= 0 else '↓'} {abs(price_chg_pct):.2f}% overall",
        "↑ UP" if price_chg >= 0 else "↓ DOWN",
        "green" if price_chg >= 0 else "red",
    ), unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════════════════════
    # CONTROL PANEL
    # ══════════════════════════════════════════════════════════════════════
    _section("⚙️ Chart Controls")
    st.markdown('<div class="ctrl-panel"><div class="ctrl-title">Display Settings</div>', unsafe_allow_html=True)

    ctrl1, ctrl2, ctrl3, ctrl4 = st.columns([1, 1, 1, 2])
    with ctrl1:
        show_buy  = st.checkbox("Show BUY signals",  value=True)
    with ctrl2:
        show_sell = st.checkbox("Show SELL signals",  value=True)
    with ctrl3:
        show_vol  = st.checkbox("Show Volume",        value=True)
    with ctrl4:
        # Date range filter if datetime available
        if price_times is not None and len(price_times.dropna()) > 0:
            valid_times = price_times.dropna().sort_values()
            date_min = valid_times.iloc[0].date()
            date_max = valid_times.iloc[-1].date()
            total_days = (date_max - date_min).days
            if total_days > 1:
                import datetime
                date_range = st.select_slider(
                    "Date Range",
                    options=pd.date_range(date_min, date_max, periods=min(200, total_days+1)).date.tolist(),
                    value=(date_min, date_max),
                )
                d_start, d_end = pd.Timestamp(date_range[0]), pd.Timestamp(date_range[1])

                # Apply filter to prices
                if price_time_col and price_time_col != "__index__":
                    mask = (prices[price_time_col] >= d_start) & (prices[price_time_col] <= d_end)
                    prices = prices[mask].reset_index(drop=True)
                    if sig_time_col and sig_time_col != "__index__":
                        smask = (signals[sig_time_col] >= d_start) & (signals[sig_time_col] <= d_end)
                        signals = signals[smask].reset_index(drop=True)
                        sig_times = signals[sig_time_col]

    # Remove volume from ohlcv if unchecked
    if not show_vol and "volume" in ohlcv:
        ohlcv_filtered = {k: v for k, v in ohlcv.items() if k != "volume"}
    else:
        ohlcv_filtered = ohlcv

    st.markdown("</div>", unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════════════════════
    # TABS: CANDLESTICK | PRICE LINES | SIGNALS | RAW DATA
    # ══════════════════════════════════════════════════════════════════════
    _section("📈 Chart Views")

    tab1, tab2, tab3, tab4 = st.tabs([
        "📊  Candlestick + Signals",
        "📉  Price Lines",
        "🎯  Signal Analysis",
        "🗂  Raw Data",
    ])

    # ── TAB 1: Candlestick ───────────────────────────────────────────────
    with tab1:
        st.markdown('<div class="chart-wrap"><div class="chart-title">📊 Candlestick Chart with Trading Signals</div>', unsafe_allow_html=True)

        if price_time_col is None:
            st.info("No datetime column detected in price data — showing index.")

        fig_candle = _candlestick_chart(
            prices, signals if has_signals else None,
            show_buy, show_sell,
            price_time_col, ohlcv_filtered,
            sig_time_col, sig_times if has_signals else None,
            sig_col,
        )
        st.plotly_chart(fig_candle, use_container_width=True, config={"displayModeBar": False})
        st.markdown("</div>", unsafe_allow_html=True)

        # Quick note on detected columns
        detected = []
        if has_ohlc:      detected.append("✓ OHLC detected")
        if "volume" in ohlcv: detected.append("✓ Volume detected")
        if has_signals:   detected.append(f"✓ Signal column: '{sig_col}'")
        if detected:
            st.markdown(
                f'<div style="font-family:Space Mono,monospace;font-size:.65rem;'
                f'color:var(--sub);padding:.2rem 0">'
                + " &nbsp;·&nbsp; ".join(detected) + "</div>",
                unsafe_allow_html=True,
            )

    # ── TAB 2: Price Lines ───────────────────────────────────────────────
    with tab2:
        st.markdown('<div class="chart-wrap"><div class="chart-title">📉 OHLC Price Lines</div>', unsafe_allow_html=True)
        if ohlcv:
            st.plotly_chart(_price_line_chart(prices, price_time_col, ohlcv_filtered),
                            use_container_width=True, config={"displayModeBar": False})
        else:
            st.info("No OHLC columns detected in price data.")
        st.markdown("</div>", unsafe_allow_html=True)

        # Price stats
        if close_col:
            p = prices[close_col]
            _section("📋 Price Statistics")
            ps1, ps2, ps3, ps4 = st.columns(4)
            ps1.markdown(_card("accent", "Current Price", f"${_safe(p.iloc[-1]):.5f}" if _safe(p.iloc[-1]) < 10 else f"${_safe(p.iloc[-1]):,.2f}", "Latest close"), unsafe_allow_html=True)
            ps2.markdown(_card("green",  "Period High",   f"${_safe(p.max()):.5f}"    if _safe(p.max()) < 10    else f"${_safe(p.max()):,.2f}",    "Max close"),    unsafe_allow_html=True)
            ps3.markdown(_card("red",    "Period Low",    f"${_safe(p.min()):.5f}"    if _safe(p.min()) < 10    else f"${_safe(p.min()):,.2f}",    "Min close"),    unsafe_allow_html=True)
            ps4.markdown(_card("yellow", "Avg Price",     f"${_safe(p.mean()):.5f}"   if _safe(p.mean()) < 10   else f"${_safe(p.mean()):,.2f}",   "Mean close"),   unsafe_allow_html=True)

    # ── TAB 3: Signal Analysis ───────────────────────────────────────────
    with tab3:
        if not has_signals:
            st.markdown(
                '<div class="result-banner warn">⚠ &nbsp; No signal direction column detected in signals data.</div>',
                unsafe_allow_html=True,
            )
        else:
            # Signal summary cards
            _section("🎯 Signal Summary")
            ss1, ss2, ss3, ss4 = st.columns(4)
            ss1.markdown(_card("purple", "Total Signals", f"{total_sigs:,}", "All directions", "ALL", "blue"), unsafe_allow_html=True)
            ss2.markdown(_card("green",  "BUY / LONG",    f"{buy_count:,}",  f"{buy_count/total_sigs*100:.1f}%"  if total_sigs else "0%", "↑ LONG",  "green"), unsafe_allow_html=True)
            ss3.markdown(_card("red",    "SELL / SHORT",  f"{sell_count:,}", f"{sell_count/total_sigs*100:.1f}%" if total_sigs else "0%", "↓ SHORT", "red"),   unsafe_allow_html=True)
            ss4.markdown(_card("yellow", "Signal Ratio",
                f"{buy_count/sell_count:.2f}x" if sell_count > 0 else "∞",
                "BUY : SELL ratio",
                "BALANCED" if sell_count > 0 and 0.8 <= buy_count/sell_count <= 1.2 else "SKEWED",
                "green" if sell_count > 0 and 0.8 <= buy_count/sell_count <= 1.2 else "orange",
            ), unsafe_allow_html=True)

            # Charts row
            _section("📊 Signal Breakdown")
            sa1, sa2 = st.columns([1, 2])

            with sa1:
                st.markdown('<div class="chart-wrap"><div class="chart-title">📊 Signal Distribution</div>', unsafe_allow_html=True)
                st.plotly_chart(_signal_distribution(signals, sig_col),
                                use_container_width=True, config={"displayModeBar": False})
                st.markdown("</div>", unsafe_allow_html=True)

            with sa2:
                if sig_times is not None:
                    st.markdown('<div class="chart-wrap"><div class="chart-title">📅 Signal Timeline</div>', unsafe_allow_html=True)
                    st.plotly_chart(_signal_timeline(signals, sig_times, sig_col),
                                    use_container_width=True, config={"displayModeBar": False})
                    st.markdown("</div>", unsafe_allow_html=True)

            # Signal columns info
            _section("🗂 Signals Data Columns")
            col_rows = "".join(
                f'<div class="stat-row">'
                f'<span class="stat-key">{col}</span>'
                f'<span class="stat-val">{str(signals[col].dtype)}</span>'
                f'</div>'
                for col in signals.columns
            )
            st.markdown(
                f'<div class="chart-wrap"><div class="chart-title">📋 Column Info</div>{col_rows}</div>',
                unsafe_allow_html=True,
            )

    # ── TAB 4: Raw Data ──────────────────────────────────────────────────
    with tab4:
        rd1, rd2 = st.columns(2)
        with rd1:
            _raw_data_preview(prices,  "📈 Price Data Preview")
        with rd2:
            _raw_data_preview(signals, "🎯 Signals Data Preview")

        # Column details side by side
        _section("📋 Schema Info")
        sc1, sc2 = st.columns(2)

        with sc1:
            st.markdown('<div class="chart-wrap"><div class="chart-title">Price Columns</div>', unsafe_allow_html=True)
            price_col_rows = "".join(
                f'<div class="stat-row">'
                f'<span class="stat-key">{col}</span>'
                f'<span class="stat-val {"yellow" if col in ohlcv.values() else ""}">{str(prices[col].dtype)}</span>'
                f'</div>'
                for col in prices.columns
            )
            st.markdown(price_col_rows, unsafe_allow_html=True)
            st.markdown("</div>", unsafe_allow_html=True)

        with sc2:
            st.markdown('<div class="chart-wrap"><div class="chart-title">Signal Columns</div>', unsafe_allow_html=True)
            sig_col_rows = "".join(
                f'<div class="stat-row">'
                f'<span class="stat-key">{col}</span>'
                f'<span class="stat-val {"yellow" if col == sig_col else ""}">{str(signals[col].dtype)}</span>'
                f'</div>'
                for col in signals.columns
            )
            st.markdown(sig_col_rows, unsafe_allow_html=True)
            st.markdown("</div>", unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════════════════════
    # NAV BUTTONS
    # ══════════════════════════════════════════════════════════════════════
    st.markdown("<div style='height:1.25rem'></div>", unsafe_allow_html=True)
    a1, a2, a3, a4 = st.columns(4)
    with a1:
        if st.button("🏠  Dashboard"):
            st.query_params["nav"] = "dashboard"
            st.session_state.page  = "dashboard"; st.rerun()
    with a2:
        if st.button("🔁  Backtest"):
            st.query_params["nav"] = "backtest"
            st.session_state.page  = "backtest"; st.rerun()
    with a3:
        if st.button("🧬  Optimise"):
            st.query_params["nav"] = "optimization"
            st.session_state.page  = "optimization"; st.rerun()
    with a4:
        if st.button("⏱️  Hours"):
            st.query_params["nav"] = "hours"
            st.session_state.page  = "hours"; st.rerun()

    st.markdown("<div style='height:3rem'></div>", unsafe_allow_html=True)