import streamlit as st

from churniq_core import load_cross_validation, load_dataset, load_prediction_backend
from churniq_pages import (
    cross_validation,
    customer_analytics,
    dashboard,
    model_performance,
    predictions,
    reports,
    segmentation,
    settings,
)


st.set_page_config(
    page_title="ChurnIQ · Customer Intelligence",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)


st.markdown(
    """
    <style>
    :root {
        --navy: #101A2D;
        --navy-2: #17243A;
        --teal: #16B8C4;
        --bg: #F4F7FA;
        --card: #FFFFFF;
        --text: #172033;
        --muted: #64748B;
        --border: #E2E8F0;
        --coral: #B85C68;
        --green: #168A78;
    }
    html, body, [class*="css"] { font-family: Inter, ui-sans-serif, system-ui, sans-serif; }
    .stApp { background: var(--bg); color: var(--text); }
    [data-testid="stHeader"] { background: transparent; }
    [data-testid="stToolbar"] { right: 1.5rem; }
    [data-testid="stSidebar"] {
        background: var(--navy);
        border-right: 1px solid rgba(255,255,255,.07);
    }
    [data-testid="stSidebar"] > div:first-child { padding: 1.15rem .9rem 1rem; }
    [data-testid="stSidebar"] * { color: #DCE5F0; }
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p { color: #9BAAC0; }
    .brand {
        display:flex; align-items:center; gap:11px; padding: 8px 8px 20px;
        border-bottom:1px solid rgba(226,232,240,.12); margin-bottom:18px;
    }
    .brand-mark {
        width:38px; height:38px; border-radius:12px; display:grid; place-items:center;
        color:#101A2D; font-size:17px; font-weight:850; background:#16B8C4;
        box-shadow:0 6px 16px rgba(22,184,196,.2);
    }
    .brand-name { color:#FFFFFF; font-size:18px; font-weight:760; line-height:1.15; }
    .brand-subtitle { color:#9BAAC0; font-size:10px; letter-spacing:.08em; text-transform:uppercase; margin-top:4px; }
    .nav-section {
        color:#71819A; font-size:9px; font-weight:750; letter-spacing:.13em;
        padding:14px 10px 6px;
    }
    [data-testid="stSidebar"] .stButton { margin:0; }
    [data-testid="stSidebar"] .stButton > button {
        min-height:38px; padding:7px 11px; border:1px solid transparent;
        border-radius:9px; text-align:left; font-size:12px; font-weight:570;
        background:transparent; color:#B8C5D6; box-shadow:none;
        justify-content:flex-start; transition:background .16s ease,color .16s ease;
    }
    [data-testid="stSidebar"] .stButton > button:hover {
        background:rgba(255,255,255,.06); border-color:transparent; color:#FFFFFF;
    }
    [data-testid="stSidebar"] .stButton > button[kind="primary"] {
        background:rgba(22,184,196,.14); color:#FFFFFF;
        border:1px solid rgba(22,184,196,.2);
    }
    [data-testid="stSidebar"] .stButton > button[kind="primary"] p { color:#FFFFFF; }
    [data-testid="stSidebar"] .sidebar-footer {
        color:#71819A; font-size:10px; margin:22px 8px 3px;
        padding-top:14px; border-top:1px solid rgba(226,232,240,.12);
    }
    .main .block-container { max-width:1500px; padding:2.1rem 2.4rem 3rem; }
    .eyebrow {
        color:#1596A1; font-size:10px; font-weight:800; letter-spacing:.15em;
        margin:2px 0 7px;
    }
    .page-title { color:var(--text); font-size:29px; font-weight:760; letter-spacing:-.035em; margin:0; }
    .page-subtitle { color:var(--muted); font-size:13px; margin:6px 0 25px; }
    .section-title { color:var(--text); font-size:16px; font-weight:700; letter-spacing:-.015em; margin:20px 0 4px; }
    .section-description { color:var(--muted); font-size:11px; margin:0 0 12px; }
    .kpi-card {
        background:var(--card); border:1px solid var(--border); border-radius:14px;
        padding:17px 18px 15px; min-height:119px;
        box-shadow:0 2px 8px rgba(16,26,45,.025);
        border-top:2px solid var(--mark-color,#16B8C4);
    }
    .kpi-top { display:flex; justify-content:space-between; align-items:center; }
    .kpi-label { color:var(--muted); font-size:11px; font-weight:640; }
    .kpi-mark { width:9px; height:9px; border-radius:50%; background:var(--mark-color,#16B8C4); }
    .kpi-value { color:var(--text); font-size:clamp(18px,1.8vw,24px); line-height:1.25; font-weight:760; letter-spacing:-.025em; margin-top:12px; }
    .kpi-note { color:#8793A5; font-size:10px; margin-top:4px; }
    .chart-card {
        background:var(--card); border:1px solid var(--border); border-radius:14px;
        padding:5px 13px 10px; margin:7px 0 11px;
    }
    .insight-strip {
        display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); gap:14px;
        border:1px solid var(--border); border-radius:13px; background:#fff; padding:16px;
    }
    .insight-strip > div { display:flex; flex-direction:column; gap:5px; }
    .insight-strip strong { color:#128F99; font-size:15px; }
    .insight-strip span { color:var(--muted); font-size:11px; line-height:1.5; }
    .result-card {
        background:var(--card); border:1px solid var(--border); border-left:4px solid var(--result-color);
        border-radius:12px; padding:19px 22px; margin:12px 0 14px;
    }
    .result-overline { color:var(--muted); font-size:9px; font-weight:800; letter-spacing:.13em; }
    .result-main { color:var(--text); font-size:24px; font-weight:760; margin:5px 0 2px; }
    .result-copy { color:var(--muted); font-size:12px; }
    .status-banner {
        display:flex; flex-wrap:wrap; gap:8px 18px; align-items:center;
        padding:12px 15px; border:1px solid rgba(22,184,196,.2);
        background:rgba(22,184,196,.055); border-radius:11px; margin:4px 0 14px;
        color:var(--muted); font-size:11px;
    }
    .status-banner strong { color:#128F99; }
    [data-testid="stDataFrame"], [data-testid="stTable"] {
        border:1px solid var(--border); border-radius:11px; overflow:hidden;
    }
    [data-testid="stMetric"] {
        background:#FFFFFF; border:1px solid var(--border); border-radius:11px;
        padding:11px 14px;
    }
    [data-testid="stMetricLabel"] { color:var(--muted); }
    [data-testid="stMetricValue"] { color:var(--text); }
    [data-testid="stForm"] {
        border:1px solid var(--border); border-radius:13px;
        background:#FFFFFF; padding:14px 16px 16px;
    }
    .stButton > button, .stDownloadButton > button, .stFormSubmitButton > button {
        border-radius:9px; min-height:38px; font-weight:650;
    }
    .stButton > button[kind="primary"], .stDownloadButton > button[kind="primary"],
    .stFormSubmitButton > button[kind="primary"] {
        background:var(--teal); color:var(--navy); border-color:var(--teal);
    }
    .stButton > button:hover, .stDownloadButton > button:hover { border-color:var(--teal); color:#087E88; }
    input, textarea, [data-baseweb="select"] > div { border-radius:8px !important; }
    [data-testid="stExpander"] { border-color:var(--border); border-radius:10px; background:#fff; }
    [data-testid="stAlert"] { border-radius:10px; }
    hr { border-color:var(--border); }
    @media (max-width: 900px) {
        .main .block-container { padding:1.7rem 1.2rem 2.5rem; }
        .page-title { font-size:26px; }
        .kpi-card { padding:14px; min-height:110px; }
        .kpi-value { font-size:22px; }
    }
    @media (max-width: 640px) {
        .main .block-container { padding:1.3rem .85rem 2rem; }
        .page-title { font-size:23px; }
        .page-subtitle { margin-bottom:18px; }
        .insight-strip { grid-template-columns:1fr; gap:12px; }
        .kpi-card { min-height:100px; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


ROUTES = [
    ("OVERVIEW", [("dashboard", "▦  Executive Dashboard")]),
    (
        "CUSTOMER INTELLIGENCE",
        [
            ("analytics", "◉  Customer Analytics"),
            ("churn", "⌁  Churn Prediction"),
            ("charges", "◈  Monthly Charges"),
            ("segmentation", "◎  Customer Segmentation"),
        ],
    ),
    (
        "MODEL INTELLIGENCE",
        [
            ("performance", "▤  Model Performance"),
            ("cross_validation", "▥  Cross Validation"),
        ],
    ),
    ("REPORTING", [("reports", "▧  Reports")]),
    ("SYSTEM", [("settings", "⚙  Settings")]),
]
with st.sidebar:
    st.markdown(
        """
        <div class="brand">
          <div class="brand-mark">C</div>
          <div><div class="brand-name">ChurnIQ</div>
          <div class="brand-subtitle">Customer intelligence platform</div></div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    current_route = st.session_state.get("churniq_route", "dashboard")
    for section, links in ROUTES:
        st.markdown(f"<div class='nav-section'>{section}</div>", unsafe_allow_html=True)
        for route, label in links:
            if st.button(
                label,
                key=f"navigation_{route}",
                type="primary" if current_route == route else "secondary",
                width="stretch",
            ):
                st.session_state["churniq_route"] = route
                st.rerun()
    st.markdown(
        "<div class='sidebar-footer'>CHURNIQ · VERSION 1.0.0</div>",
        unsafe_allow_html=True,
    )


try:
    dataset = load_dataset()
    backend = load_prediction_backend()
    models = backend["models"]
    cv_results = load_cross_validation()
except Exception as exc:
    st.error(f"ChurnIQ could not initialize its local data or saved models: {exc}")
    st.stop()

route = st.session_state.get("churniq_route", "dashboard")
if route == "dashboard":
    dashboard.render(dataset)
elif route == "analytics":
    customer_analytics.render(dataset)
elif route == "churn":
    predictions.render_churn(backend)
elif route == "charges":
    predictions.render_charges(backend)
elif route == "performance":
    model_performance.render(models)
elif route == "cross_validation":
    cross_validation.render(cv_results)
elif route == "segmentation":
    segmentation.render(dataset)
elif route == "reports":
    reports.render(dataset, models, cv_results)
elif route == "settings":
    settings.render(dataset, models, cv_results)
else:
    st.session_state["churniq_route"] = "dashboard"
    st.rerun()
