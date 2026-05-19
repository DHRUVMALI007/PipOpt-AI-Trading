import time
import pandas as pd
import streamlit as st

# ──────────────────────────────────────────────────────────────────────────────
# PAGE CONFIG
# ──────────────────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="PipOpt · AI Trading",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ──────────────────────────────────────────────────────────────────────────────
# SESSION DEFAULTS
# ──────────────────────────────────────────────────────────────────────────────
DEFAULTS = {
    "page": "dashboard",
    "data_loaded": False,
    "signals_df": None,
    "prices_df": None,
    "trades": None,
    "metrics": None,
    "sl": 5.0,
    "tp": 10.0,
}

for key, value in DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ──────────────────────────────────────────────────────────────────────────────
# HELPERS
# ──────────────────────────────────────────────────────────────────────────────
def navigate(page_name: str):
    st.session_state["page"] = page_name
    st.rerun()


def has_uploaded_data():
    return (
        st.session_state.get("data_loaded", False)
        and st.session_state.get("signals_df") is not None
        and st.session_state.get("prices_df") is not None
    )


def require_data():
    if not has_uploaded_data():
        st.error("❌ No data found. Please upload data first.")
        st.stop()


# ──────────────────────────────────────────────────────────────────────────────
# CSS
# ──────────────────────────────────────────────────────────────────────────────
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&family=Syne:wght@400;600;700;800&display=swap');

:root {
    --bg:      #080c12;
    --surface: #0d1320;
    --surface2:#111827;
    --border:  #1c2740;
    --muted:   #2a3a5a;
    --text:    #e8edf8;
    --sub:     #6b7fa8;
    --accent:  #00e5ff;
    --green:   #00e676;
    --red:     #ff1744;
    --yellow:  #ffd600;
    --purple:  #7c4dff;
}

html, body {
    margin: 0 !important;
    padding: 0 !important;
    background: var(--bg) !important;
}

[data-testid="stHeader"],
[data-testid="stToolbar"],
[data-testid="stDecoration"],
[data-testid="stStatusWidget"],
#MainMenu, footer, header {
    display: none !important;
    height: 0 !important;
    min-height: 0 !important;
    visibility: hidden !important;
}

[data-testid="stAppViewContainer"],
[data-testid="stApp"] {
    background: var(--bg) !important;
    color: var(--text) !important;
    font-family: 'Syne', sans-serif !important;
}

section.main,
section[data-testid="stMain"],
.main {
    padding-top: 0 !important;
    margin-top: 0 !important;
}

.main .block-container,
[data-testid="block-container"],
div.block-container {
    padding-top: 0 !important;
    margin-top: 0 !important;
    padding-left: 0 !important;
    padding-right: 0 !important;
    padding-bottom: 2rem !important;
    max-width: 100% !important;
}

[data-testid="stSidebar"] {
    display: none !important;
}

/* remove extra blank space around columns */
div[data-testid="stHorizontalBlock"] {
    gap: 0.8rem !important;
}

/* NAV HEADER */
.nav-shell {
    width: 100%;
    background: rgba(8,12,18,.98);
    border-bottom: 1px solid var(--border);
    padding: 0.7rem 1.4rem 0.55rem 1.4rem;
    box-sizing: border-box;
    margin: 0 !important;
}

.nav-brand-row {
    display: flex;
    align-items: center;
    gap: 1.4rem;
    white-space: nowrap;
    overflow: hidden;
}

.nav-logo {
    font-family: 'Space Mono', monospace;
    font-size: 1.05rem;
    font-weight: 700;
    color: var(--accent);
    letter-spacing: .04em;
    margin: 0;
    padding: 0;
    line-height: 1;
    white-space: nowrap;
}

.nav-logo span {
    color: var(--sub);
}

.nav-status {
    display: flex;
    align-items: center;
    gap: 0.45rem;
    font-family: 'Space Mono', monospace;
    font-size: .74rem;
    color: var(--sub);
    letter-spacing: .04em;
    line-height: 1;
    white-space: nowrap;
    margin: 0;
    padding: 0;
}

.dot-live, .dot-idle {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    flex-shrink: 0;
}

.dot-live {
    background: var(--green);
    animation: pulse 2s infinite;
}

.dot-idle {
    background: var(--muted);
}

@keyframes pulse {
    0%,100% { box-shadow: 0 0 0 0 rgba(0,230,118,.5); }
    50%     { box-shadow: 0 0 0 6px rgba(0,230,118,0); }
}

/* nav button row on same level visually */
.nav-btn-row {
    padding: 0.55rem 1.4rem 0.4rem 1.4rem;
    border-bottom: 1px solid var(--border);
    background: rgba(8,12,18,.98);
    margin: 0 !important;
}

.nav-btn-row .stButton > button {
    width: 100% !important;
    height: 50px !important;
    border-radius: 12px !important;
    border: 1px solid var(--border) !important;
    background: rgba(13,19,32,.95) !important;
    color: var(--sub) !important;
    font-family: 'Space Mono', monospace !important;
    font-size: .72rem !important;
    letter-spacing: .05em !important;
    margin: 0 !important;
    box-shadow: none !important;
}

.nav-btn-row .stButton > button:hover {
    border-color: var(--accent) !important;
    color: var(--accent) !important;
    background: rgba(0,229,255,.06) !important;
}

.nav-btn-row .stButton > button:focus {
    border-color: var(--accent) !important;
    color: var(--accent) !important;
    box-shadow: 0 0 0 1px rgba(0,229,255,.25) !important;
}

/* content starts very close under nav */
.content-pad {
    padding: 0.35rem 2rem 2rem 2rem !important;
    max-width: 1560px;
    margin: 0 auto !important;
}

/* upload page */
.upload-hero {
    text-align: center;
    padding: 0.8rem 1rem 1.25rem !important;
    margin: 0 !important;
}
.upload-hero-title {
    font-size: 2.8rem;
    font-weight: 800;
    line-height: 1.15;
    letter-spacing: -0.01em;
    color: var(--text);
    margin: 0 0 .75rem 0;
}
.upload-hero-title span { color: var(--accent); }

.upload-hero-sub {
    font-family: 'Space Mono', monospace;
    font-size: .82rem;
    color: var(--sub);
    letter-spacing: .06em;
    margin: 0;
}

.upload-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 2rem 1.75rem 1.25rem;
    box-shadow: 0 8px 32px rgba(0,0,0,.4);
    position: relative;
    overflow: hidden;
    transition: border-color .2s;
    margin-bottom: .5rem;
}
.upload-card::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 2px;
}
.upload-card.signals::before { background: var(--accent); }
.upload-card.prices::before  { background: var(--green); }

.upload-card-icon  { font-size: 1.8rem; margin-bottom: .6rem; }
.upload-card-title { font-size: 1rem; font-weight: 700; color: var(--text); margin-bottom: .3rem; }
.upload-card-desc  {
    font-family: 'Space Mono', monospace;
    font-size: .72rem;
    color: var(--sub);
    line-height: 1.65;
    margin-bottom: 1.1rem;
}

[data-testid="stFileUploader"] > div {
    background: var(--surface2) !important;
    border: 1px dashed var(--muted) !important;
    border-radius: 10px !important;
    padding: 1rem !important;
}
[data-testid="stFileUploader"] > div:hover {
    border-color: var(--accent) !important;
}

[data-testid="stFileUploaderDropzone"] p,
[data-testid="stFileUploaderDropzone"] span {
    font-family: 'Space Mono', monospace !important;
    font-size: .72rem !important;
    color: var(--sub) !important;
}

[data-testid="stFileUploaderDropzone"] button {
    background: rgba(0,229,255,.1) !important;
    border: 1px solid rgba(0,229,255,.4) !important;
    color: var(--accent) !important;
    font-family: 'Space Mono', monospace !important;
    font-size: .7rem !important;
    border-radius: 6px !important;
    padding: .3rem .85rem !important;
}

.status-strip {
    display: flex;
    justify-content: center;
    gap: 3rem;
    padding: .75rem 0 1.25rem;
    font-family: 'Space Mono', monospace;
    font-size: .72rem;
    letter-spacing: .08em;
}
.status-item {
    display: flex;
    align-items: center;
    gap: .5rem;
}

.ov-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 1rem 1.25rem;
    text-align: center;
}
.ov-label {
    font-family: 'Space Mono', monospace;
    font-size: .65rem;
    letter-spacing: .12em;
    text-transform: uppercase;
    color: var(--sub);
    margin-bottom: .4rem;
}
.ov-value {
    font-size: 1.75rem;
    font-weight: 800;
    color: var(--text);
}

.section-label {
    font-family: 'Space Mono', monospace;
    font-size: .68rem;
    letter-spacing: .14em;
    text-transform: uppercase;
    color: var(--sub);
    margin: 1.2rem 0 .6rem;
}

[data-testid="stTabs"] [role="tablist"] {
    border-bottom: 1px solid var(--border) !important;
}
[data-testid="stTabs"] button[role="tab"] {
    font-family: 'Space Mono', monospace !important;
    font-size: .72rem !important;
    color: var(--sub) !important;
    letter-spacing: .07em !important;
    padding: .5rem 1.2rem !important;
    border-radius: 0 !important;
    border: none !important;
    border-bottom: 2px solid transparent !important;
    background: transparent !important;
}
[data-testid="stTabs"] button[role="tab"][aria-selected="true"] {
    color: var(--accent) !important;
    border-bottom-color: var(--accent) !important;
}

[data-testid="stProgressBar"] > div > div {
    background: linear-gradient(90deg,var(--accent),var(--green)) !important;
    border-radius: 3px !important;
}

.done-banner {
    text-align: center;
    padding: 1.25rem;
    font-family: 'Space Mono', monospace;
    font-size: .82rem;
    letter-spacing: .1em;
    color: var(--green);
    border: 1px solid rgba(0,230,118,.2);
    border-radius: 10px;
    background: rgba(0,230,118,.04);
    margin-top: 1rem;
}

.wait-msg {
    text-align: center;
    padding: 2rem;
    font-family: 'Space Mono', monospace;
    font-size: .72rem;
    letter-spacing: .12em;
    color: var(--muted);
}
</style>
""",
    unsafe_allow_html=True,
)

# ──────────────────────────────────────────────────────────────────────────────
# TOP BRAND BAR: PipOpt · AI + AWAITING DATA IN ONE LINE
# ──────────────────────────────────────────────────────────────────────────────


# ──────────────────────────────────────────────────────────────────────────────
# NAV BUTTONS
# ──────────────────────────────────────────────────────────────────────────────


c0, c1, c2, c3, c4, c5 = st.columns([2,1,1,1,1,1])

# LEFT SIDE LOGO (NOT BUTTON)
with c0:
    st.markdown(
        """
        <div style="
            font-family: 'Space Mono', monospace;
            font-size: 1.4rem;
            font-weight: 700;
            color: #00e5ff;
            padding-bottom: 12px;
        ">
            PipOpt
        </div>
        """,
        unsafe_allow_html=True
    )

# NAV BUTTONS
with c1:
    if st.button("Dashboard", key="nav_dashboard"):
        navigate("dashboard")

with c2:
    if st.button("Backtest", key="nav_backtest"):
        navigate("backtest")

with c3:
    if st.button("Optimization", key="nav_optimization"):
        navigate("optimization")

with c4:
    if st.button("Hours", key="nav_hours"):
        navigate("hours")

with c5:
    if st.button("Charts", key="nav_charts"):
        navigate("charts")

st.markdown("</div>", unsafe_allow_html=True)


# ──────────────────────────────────────────────────────────────────────────────
# UPLOAD SCREEN
# ──────────────────────────────────────────────────────────────────────────────
if not has_uploaded_data():
    st.markdown(
        """
        <div class="upload-hero">
            <div class="upload-hero-title">Upload Your<br><span>Trading Data</span></div>
            <div class="upload-hero-sub">CSV files · Signals + Prices · Auto-backtest on load</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    up1, up2 = st.columns(2, gap="large")

    with up1:
        st.markdown(
            """
            <div class="upload-card signals">
                <div class="upload-card-icon">📈</div>
                <div class="upload-card-title">Signals Dataset</div>
                <div class="upload-card-desc">
                    Trade entry signals with timestamps,<br>
                    direction, and confidence scores.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        signals_file = st.file_uploader(
            "signals",
            type=["csv"],
            key="upload_signals",
            label_visibility="collapsed",
        )

    with up2:
        st.markdown(
            """
            <div class="upload-card prices">
                <div class="upload-card-icon">💹</div>
                <div class="upload-card-title">Price Dataset</div>
                <div class="upload-card-desc">
                    OHLCV market data aligned to your<br>
                    signal timestamps for execution.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        prices_file = st.file_uploader(
            "prices",
            type=["csv"],
            key="upload_prices",
            label_visibility="collapsed",
        )

    sig_ok = signals_file is not None
    prc_ok = prices_file is not None
    both_ok = sig_ok and prc_ok

    sig_color = "#00e676" if sig_ok else "#2a3a5a"
    prc_color = "#00e676" if prc_ok else "#2a3a5a"
    run_color = "#00e5ff" if both_ok else "#2a3a5a"

    sig_dot = "dot-live" if sig_ok else "dot-idle"
    prc_dot = "dot-live" if prc_ok else "dot-idle"
    run_dot = "dot-live" if both_ok else "dot-idle"

    sig_lbl = "SIGNALS READY" if sig_ok else "SIGNALS PENDING"
    prc_lbl = "PRICES READY" if prc_ok else "PRICES PENDING"
    run_lbl = "⚡ READY TO RUN" if both_ok else "— WAITING"

    st.markdown(
        f"""
        <div class="status-strip">
            <div class="status-item"><div class="{sig_dot}"></div><span style="color:{sig_color}">{sig_lbl}</span></div>
            <div class="status-item"><div class="{prc_dot}"></div><span style="color:{prc_color}">{prc_lbl}</span></div>
            <div class="status-item"><div class="{run_dot}"></div><span style="color:{run_color}">{run_lbl}</span></div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if both_ok:
        try:
            signals_df = pd.read_csv(signals_file)
            prices_df = pd.read_csv(prices_file)
        except Exception as e:
            st.error(f"❌ Error reading CSV files: {e}")
            st.markdown("</div>", unsafe_allow_html=True)
            st.stop()

        if signals_df.empty or prices_df.empty:
            st.error("❌ One of the datasets is empty.")
            st.markdown("</div>", unsafe_allow_html=True)
            st.stop()

        st.markdown('<div class="section-label">📊 Dataset Overview</div>', unsafe_allow_html=True)

        sr, sc = signals_df.shape
        pr, pc = prices_df.shape

        o1, o2, o3, o4 = st.columns(4)
        o1.markdown(f'<div class="ov-card"><div class="ov-label">Signal Rows</div><div class="ov-value">{sr:,}</div></div>', unsafe_allow_html=True)
        o2.markdown(f'<div class="ov-card"><div class="ov-label">Signal Cols</div><div class="ov-value">{sc}</div></div>', unsafe_allow_html=True)
        o3.markdown(f'<div class="ov-card"><div class="ov-label">Price Rows</div><div class="ov-value">{pr:,}</div></div>', unsafe_allow_html=True)
        o4.markdown(f'<div class="ov-card"><div class="ov-label">Price Cols</div><div class="ov-value">{pc}</div></div>', unsafe_allow_html=True)

        st.markdown('<div class="section-label">👁 Data Preview</div>', unsafe_allow_html=True)
        t1, t2 = st.tabs(["📈 Signals", "💹 Prices"])
        with t1:
            st.dataframe(signals_df.head(10), use_container_width=True)
        with t2:
            st.dataframe(prices_df.head(10), use_container_width=True)

        st.markdown('<div class="section-label">⚡ Running Backtest</div>', unsafe_allow_html=True)

        bar = st.progress(0, text="Initialising engine…")
        for i in range(1, 35):
            time.sleep(0.01)
            bar.progress(i, text=f"Loading data… {i}%")

        try:
            from PipOpt import PipOpt

            model = PipOpt(signals_df, prices_df, 5.0, 10.0)
            bar.progress(40, text="Running strategy…")
            trades, metrics = model.run_backtest()
        except Exception as e:
            st.error(f"❌ Backtest error: {e}")
            st.markdown("</div>", unsafe_allow_html=True)
            st.stop()

        for i in range(40, 100):
            time.sleep(0.004)
            bar.progress(i, text=f"Processing results… {i}%")

        bar.progress(100, text="Complete")

        st.session_state["signals_df"] = signals_df
        st.session_state["prices_df"] = prices_df
        st.session_state["trades"] = trades
        st.session_state["metrics"] = metrics
        st.session_state["data_loaded"] = True
        st.session_state["page"] = "dashboard"

        st.markdown(
            '<div class="done-banner">✓ BACKTEST COMPLETE — REDIRECTING TO DASHBOARD</div>',
            unsafe_allow_html=True,
        )

        time.sleep(1)
        st.rerun()

    else:
        st.markdown(
            '<div class="wait-msg">── UPLOAD BOTH FILES TO CONTINUE ──</div>',
            unsafe_allow_html=True,
        )

    st.markdown("</div>", unsafe_allow_html=True)
    st.stop()

# ──────────────────────────────────────────────────────────────────────────────
# ROUTING
# ──────────────────────────────────────────────────────────────────────────────
page = st.session_state.get("page", "dashboard")

if page == "dashboard":
    require_data()
    from views.dashboard import show_dashboard
    show_dashboard()

elif page == "backtest":
    require_data()
    from views.backtest import show_backtest
    show_backtest()

elif page == "optimization":
    require_data()
    from views.optimization import show_optimization
    show_optimization()

elif page == "hours":
    require_data()
    from views.hours import show_hours
    show_hours()

elif page == "charts":
    require_data()
    from views.charts import show_charts
    show_charts()

else:
    st.session_state["page"] = "dashboard"
    require_data()
    from views.dashboard import show_dashboard
    show_dashboard()

st.markdown("</div>", unsafe_allow_html=True)