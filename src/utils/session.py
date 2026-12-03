"""
BusinessPulse 360: Session State & Global Filter Manager
Maintains cross-page state, data caching, connection status, global CSS theming, and sidebar filters.
Engineered for a premium enterprise light-canvas BI experience with a deep navy (#101828) sidebar.
"""

from datetime import datetime
from typing import Dict, Any, Tuple, Optional
import streamlit as st
import pandas as pd
from ..database.connection import get_db_manager
from ..database.operations import load_all_data, build_unified_orders_df
from .visualizer import clean_html


def inject_custom_css():
    """
    Injects enterprise SaaS CSS theming across all Streamlit pages:
    - Light grey canvas background (#F8FAFC)
    - Deep navy sidebar (#101828) with compact high-contrast controls
    - White KPI cards (#FFFFFF) with subtle borders (#EAECF0) and soft shadows
    - Royal blue (#2563EB) primary highlights and Teal (#14B8A6) positive accents
    - Responsive layout (fluid width, no horizontal overflow, graceful tablet/mobile stacking)
    """
    css = """
    <style>
    /* 1. Global Reset & Enterprise Light Canvas */
    .stApp {
        background-color: #F8FAFC !important;
        color: #0F172A !important;
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif !important;
    }

    /* 2. Main content container width and generous breathing room */
    .main .block-container {
        padding-top: 1.5rem !important;
        padding-bottom: 3.5rem !important;
        padding-left: 2.5rem !important;
        padding-right: 2.5rem !important;
        max-width: 100% !important;
    }

    /* 3. Typography & Clean Hierarchy */
    h1, h2, h3, h4, h5, h6 {
        color: #101828 !important;
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif !important;
        letter-spacing: -0.02em !important;
        font-weight: 700 !important;
    }
    h1 { font-size: 2.0rem !important; margin-bottom: 0.4rem !important; line-height: 1.25 !important; }
    h2 { font-size: 1.45rem !important; margin-top: 1.2rem !important; }
    h3 { font-size: 1.2rem !important; margin-top: 1rem !important; }
    h4 { font-size: 1.05rem !important; }

    p, span, label {
        color: #344054;
    }

    /* 4. Deep Navy Sidebar Styling (#101828) */
    section[data-testid="stSidebar"] {
        background-color: #101828 !important;
        border-right: 1px solid #1D2939 !important;
    }
    section[data-testid="stSidebar"] .block-container {
        padding-top: 1.2rem !important;
        padding-left: 1.1rem !important;
        padding-right: 1.1rem !important;
        max-width: 100% !important;
    }
    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3,
    section[data-testid="stSidebar"] p,
    section[data-testid="stSidebar"] span,
    section[data-testid="stSidebar"] label {
        color: #F8FAFC !important;
    }
    section[data-testid="stSidebar"] hr {
        border-color: #1D2939 !important;
        margin: 14px 0 !important;
    }

    /* 5. Custom White KPI Card Component */
    .bp-kpi-card {
        background: #FFFFFF;
        border: 1px solid #EAECF0;
        border-radius: 12px;
        padding: 16px 18px;
        margin-bottom: 14px;
        min-height: 124px;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        box-sizing: border-box;
        box-shadow: 0 1px 3px 0 rgba(16, 24, 40, 0.08), 0 1px 2px -1px rgba(16, 24, 40, 0.06);
        transition: all 0.2s ease-in-out;
    }
    .bp-kpi-card:hover {
        border-color: #2563EB;
        box-shadow: 0 4px 8px -2px rgba(37, 99, 235, 0.12), 0 2px 4px -2px rgba(16, 24, 40, 0.06);
        transform: translateY(-1px);
    }
    .bp-kpi-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 8px;
        margin-bottom: 4px;
    }
    .bp-kpi-title {
        color: #475467;
        font-size: 11.5px;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.04em;
        line-height: 1.3;
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
        flex: 1;
        min-width: 0;
    }
    .bp-kpi-value {
        color: #101828;
        font-size: clamp(20px, 1.8vw, 25px);
        font-weight: 800;
        letter-spacing: -0.02em;
        line-height: 1.25;
        margin: 4px 0;
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
    }
    .bp-kpi-subtext {
        color: #667085;
        font-size: 11px;
        font-weight: 500;
        line-height: 1.3;
        margin-top: 4px;
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
    }

    /* 6. Native Streamlit Metric Fallback Styling */
    [data-testid="stMetric"] {
        background-color: #FFFFFF !important;
        border: 1px solid #EAECF0 !important;
        border-radius: 12px !important;
        padding: 14px 16px !important;
        min-height: 124px !important;
        display: flex !important;
        flex-direction: column !important;
        justify-content: space-between !important;
        box-sizing: border-box !important;
        box-shadow: 0 1px 3px 0 rgba(16, 24, 40, 0.08) !important;
    }
    [data-testid="stMetricLabel"] {
        color: #475467 !important;
        font-size: 11.5px !important;
        font-weight: 700 !important;
        text-transform: uppercase !important;
        letter-spacing: 0.04em !important;
    }
    [data-testid="stMetricValue"] {
        color: #101828 !important;
        font-size: 24px !important;
        font-weight: 800 !important;
    }

    /* 7. Buttons, Inputs & Multiselects */
    .stButton > button {
        background: #2563EB !important;
        color: #FFFFFF !important;
        font-weight: 600 !important;
        border-radius: 8px !important;
        border: none !important;
        padding: 0.5rem 1rem !important;
        box-shadow: 0 1px 2px 0 rgba(16, 24, 40, 0.05) !important;
        transition: all 0.2s ease !important;
    }
    .stButton > button:hover {
        background: #1D4ED8 !important;
        box-shadow: 0 4px 8px -2px rgba(37, 99, 235, 0.25) !important;
    }

    /* Secondary buttons inside sidebar */
    section[data-testid="stSidebar"] .stButton > button {
        background: #1D2939 !important;
        border: 1px solid #344054 !important;
        color: #F8FAFC !important;
    }
    section[data-testid="stSidebar"] .stButton > button:hover {
        background: #2563EB !important;
        border-color: #2563EB !important;
    }

    /* 8. Tabs Modern Enterprise Styling */
    .stTabs [data-baseweb="tab-list"] {
        background-color: #F1F5F9 !important;
        border-radius: 10px !important;
        padding: 4px !important;
        gap: 6px !important;
        border: 1px solid #E2E8F0 !important;
    }
    .stTabs [data-baseweb="tab"] {
        color: #475467 !important;
        border-radius: 7px !important;
        padding: 8px 16px !important;
        font-weight: 600 !important;
        border: none !important;
    }
    .stTabs [aria-selected="true"] {
        background-color: #FFFFFF !important;
        color: #2563EB !important;
        box-shadow: 0 1px 3px 0 rgba(16, 24, 40, 0.1) !important;
    }

    /* 9. Dataframe & Tables Enterprise Styling */
    [data-testid="stDataFrame"] {
        border: 1px solid #EAECF0 !important;
        border-radius: 10px !important;
        background: #FFFFFF !important;
        box-shadow: 0 1px 3px 0 rgba(16, 24, 40, 0.05) !important;
    }

    /* 10. Native Containers & Borders */
    [data-testid="stVerticalBlockBorderWrapper"] {
        border-color: #EAECF0 !important;
        border-radius: 12px !important;
        background: #FFFFFF !important;
    }

    /* 11. Expanders Enterprise Styling */
    [data-testid="stExpander"] {
        border: 1px solid #EAECF0 !important;
        border-radius: 10px !important;
        background: #FFFFFF !important;
        box-shadow: 0 1px 2px 0 rgba(16, 24, 40, 0.04) !important;
    }

    /* 12. Responsive Design Media Queries */
    @media (max-width: 1024px) {
        .main .block-container {
            padding-left: 1.5rem !important;
            padding-right: 1.5rem !important;
        }
        .bp-kpi-value {
            font-size: 21px !important;
        }
        .bp-kpi-card {
            min-height: 114px !important;
            padding: 14px 16px !important;
        }
    }
    @media (max-width: 640px) {
        .main .block-container {
            padding-left: 0.8rem !important;
            padding-right: 0.8rem !important;
            padding-top: 1rem !important;
        }
        .bp-kpi-title {
            font-size: 10.5px !important;
        }
        .bp-kpi-value {
            font-size: 19px !important;
        }
        .bp-kpi-card {
            margin-bottom: 10px !important;
            min-height: 105px !important;
        }
    }
    </style>
    """
    st.markdown(clean_html(css), unsafe_allow_html=True)


def init_session_state():
    """Initializes global session variables if not already initialized."""
    if "initialized" not in st.session_state:
        st.session_state["initialized"] = True
        st.session_state["active_mode"] = "demo"  # 'demo', 'mysql', 'custom_upload'
        st.session_state["datasets"] = {}
        st.session_state["master_df"] = None
        st.session_state["filtered_df"] = None
        st.session_state["uploaded_df"] = None
        st.session_state["uploaded_filename"] = None
        st.session_state["last_refresh"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # Check MySQL status
        db = get_db_manager()
        is_conn, msg = db.test_mysql_connection()
        st.session_state["db_connected"] = is_conn
        st.session_state["db_message"] = msg

        # Load initial demo dataset
        _reload_data(force_demo=True)


def _reload_data(force_demo: bool = False):
    """Loads raw tables and builds the unified master DataFrame."""
    datasets = load_all_data(force_demo=force_demo)
    master = build_unified_orders_df(datasets)
    st.session_state["datasets"] = datasets
    st.session_state["master_df"] = master
    st.session_state["filtered_df"] = master.copy()
    st.session_state["last_refresh"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def switch_mode(mode: str):
    """Switches application data source mode ('demo', 'mysql', 'custom_upload')."""
    st.session_state["active_mode"] = mode
    if mode == "demo":
        _reload_data(force_demo=True)
    elif mode == "mysql":
        _reload_data(force_demo=False)
    st.session_state["last_refresh"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def set_uploaded_data(df: pd.DataFrame, filename: str):
    """Stores validated and cleaned uploaded dataset into active session."""
    st.session_state["uploaded_df"] = df
    st.session_state["uploaded_filename"] = filename
    st.session_state["active_mode"] = "custom_upload"
    st.session_state["master_df"] = df
    st.session_state["filtered_df"] = df.copy()
    st.session_state["last_refresh"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def get_active_data() -> pd.DataFrame:
    """Returns the current filtered dataset for analysis."""
    if "filtered_df" in st.session_state and st.session_state["filtered_df"] is not None:
        return st.session_state["filtered_df"]
    if "master_df" in st.session_state and st.session_state["master_df"] is not None:
        return st.session_state["master_df"]
    init_session_state()
    return st.session_state["filtered_df"]


def render_sidebar_filters() -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """
    Renders standardized global filters in the Streamlit deep navy sidebar:
    - Injects custom CSS styling
    - Sleek branding logo
    - Data source badge card
    - Date range filter
    - State multiselect
    - Category multiselect
    - Compact refresh & reset triggers
    """
    init_session_state()
    inject_custom_css()

    header_html = """
    <div style="padding: 6px 0 14px 0; border-bottom: 1px solid #1D2939; margin-bottom: 14px;">
        <div style="font-size: 19px; font-weight: 800; color: #FFFFFF; letter-spacing: -0.02em; display: flex; align-items: center; gap: 6px;">
            ⚡ BusinessPulse <span style="color: #60A5FA;">360</span>
        </div>
        <div style="font-size: 11px; color: #98A2B3; font-weight: 500; margin-top: 2px;">
            Enterprise BI & Decision Support System
        </div>
    </div>
    """
    st.sidebar.markdown(clean_html(header_html), unsafe_allow_html=True)

    # Mode Indicator Pill Card (Deep Navy Themed)
    mode = st.session_state.get("active_mode", "demo")
    if mode == "demo":
        badge_color = "#14B8A6"
        badge_text = "🟢 Built-in Olist Demo"
    elif mode == "mysql":
        badge_color = "#3B82F6" if st.session_state.get("db_connected") else "#EF4444"
        badge_text = "🔵 MySQL Database" if st.session_state.get("db_connected") else "🔴 MySQL Offline"
    else:
        badge_color = "#8B5CF6"
        badge_text = f"🟣 Custom ({st.session_state.get('uploaded_filename', 'data')})"

    badge_html = f"""
    <div style="background: #1D2939; border: 1px solid #344054; border-radius: 8px; padding: 10px 12px; margin-bottom: 14px;">
        <div style="font-size: 10px; color: #98A2B3; text-transform: uppercase; font-weight: 700; letter-spacing: 0.04em;">Active Data Source</div>
        <div style="font-size: 12.5px; color: {badge_color}; font-weight: 700; margin-top: 2px;">{badge_text}</div>
        <div style="font-size: 10.5px; color: #667085; margin-top: 4px;">Refreshed: {st.session_state.get('last_refresh', 'Just now')}</div>
    </div>
    """
    st.sidebar.markdown(clean_html(badge_html), unsafe_allow_html=True)

    # Master Data Slice
    master = st.session_state.get("master_df")
    if master is None or master.empty:
        _reload_data(force_demo=True)
        master = st.session_state.get("master_df")

    st.sidebar.markdown("### 🔍 Global Filters")

    filters_applied: Dict[str, Any] = {"Data Source": badge_text}
    filtered = master.copy()

    # 1. Date Range Filter
    date_col = "order_purchase_timestamp" if "order_purchase_timestamp" in filtered.columns else "order_date"
    if date_col in filtered.columns and not filtered.empty:
        filtered[date_col] = pd.to_datetime(filtered[date_col], errors="coerce")
        min_date = filtered[date_col].min()
        max_date = filtered[date_col].max()

        if pd.notna(min_date) and pd.notna(max_date) and min_date != max_date:
            date_range = st.sidebar.date_input(
                "Order Date Horizon",
                value=(min_date.date(), max_date.date()),
                min_value=min_date.date(),
                max_value=max_date.date()
            )
            if isinstance(date_range, tuple) and len(date_range) == 2:
                start_dt, end_dt = date_range
                filtered = filtered[
                    (filtered[date_col].dt.date >= start_dt) & (filtered[date_col].dt.date <= end_dt)
                ]
                filters_applied["Date Range"] = f"{start_dt} to {end_dt}"

    # 2. State Filter
    state_col = "customer_state" if "customer_state" in filtered.columns else "state"
    if state_col in filtered.columns and not filtered.empty:
        all_states = sorted(filtered[state_col].dropna().unique().tolist())
        selected_states = st.sidebar.multiselect("Geographic State", options=all_states)
        if selected_states:
            filtered = filtered[filtered[state_col].isin(selected_states)]
            filters_applied["States"] = ", ".join(selected_states)

    # 3. Category Filter
    cat_col = "category_name" if "category_name" in filtered.columns else "product_category_name"
    if cat_col in filtered.columns and not filtered.empty:
        all_cats = sorted(filtered[cat_col].dropna().unique().tolist())
        selected_cats = st.sidebar.multiselect("Product Category", options=all_cats)
        if selected_cats:
            filtered = filtered[filtered[cat_col].isin(selected_cats)]
            filters_applied["Categories"] = ", ".join(selected_cats)

    # Save to session
    st.session_state["filtered_df"] = filtered

    # Quick Reset & Reload Buttons
    col1, col2 = st.sidebar.columns(2)
    with col1:
        if st.sidebar.button("🔄 Refresh", use_container_width=True):
            _reload_data(force_demo=(mode == "demo"))
            st.rerun()
    with col2:
        if mode != "demo" and st.sidebar.button("⏪ Reset", use_container_width=True):
            switch_mode("demo")
            st.rerun()

    st.sidebar.markdown("---")
    disclaimer_html = """
    <div style="font-size: 11px; color: #98A2B3; line-height: 1.4;">
        <strong style="color: #F8FAFC;">Enterprise BI Portfolio</strong><br>
        Demonstrates production SQL, analytics modeling, and decision support.
    </div>
    """
    st.sidebar.markdown(clean_html(disclaimer_html), unsafe_allow_html=True)

    return filtered, filters_applied
