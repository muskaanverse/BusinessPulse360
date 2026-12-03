"""
BusinessPulse 360: Advanced Business Intelligence & Decision Support System
Main Entrypoint & Executive Gateway
Engineered for a premium enterprise light-canvas BI experience with Royal Blue & Teal accents.
"""

import streamlit as st
import pandas as pd
from src.utils.session import init_session_state, render_sidebar_filters, switch_mode
from src.analytics.kpis import calculate_executive_kpis
from src.utils.visualizer import render_kpi_card, render_module_header, clean_html
from src.utils.formatting import format_currency, format_percent, format_number

# 1. Page Configuration
st.set_page_config(
    page_title="BusinessPulse 360 | Enterprise BI & Decision Support",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 2. Initialize Session and Global Sidebar Filters
init_session_state()
filtered_df, filters_applied = render_sidebar_filters()

# 3. Main Enterprise Header Banner
header_html = """
<div style="background: #FFFFFF; border: 1px solid #EAECF0; border-left: 5px solid #2563EB; padding: 22px 28px; border-radius: 12px; margin-bottom: 20px; box-shadow: 0 1px 3px 0 rgba(16, 24, 40, 0.08), 0 1px 2px -1px rgba(16, 24, 40, 0.06);">
    <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 16px;">
        <div>
            <h1 style="color: #101828; margin: 0; font-size: 28px; font-weight: 800; letter-spacing: -0.02em;">
                BusinessPulse <span style="color: #2563EB;">360</span>
            </h1>
            <p style="color: #475467; margin: 5px 0 0 0; font-size: 14.5px; font-weight: 500;">
                Turn Business Data Into Better Decisions • Enterprise BI & Decision Support Platform
            </p>
        </div>
        <div style="display: flex; gap: 8px; flex-wrap: wrap;">
            <span style="background: #EFF6FF; color: #2563EB; border: 1px solid #BFDBFE; padding: 5px 12px; border-radius: 9999px; font-size: 11.5px; font-weight: 600;">
                Python 3.10+
            </span>
            <span style="background: #F0FDFA; color: #0D9488; border: 1px solid #99F6E4; padding: 5px 12px; border-radius: 9999px; font-size: 11.5px; font-weight: 600;">
                MySQL 8.0 & SQLAlchemy
            </span>
            <span style="background: #EEF2FF; color: #4F46E5; border: 1px solid #C7D2FE; padding: 5px 12px; border-radius: 9999px; font-size: 11.5px; font-weight: 600;">
                Streamlit & Plotly
            </span>
            <span style="background: #FFFBEB; color: #B45309; border: 1px solid #FDE68A; padding: 5px 12px; border-radius: 9999px; font-size: 11.5px; font-weight: 600;">
                Power BI Companion
            </span>
        </div>
    </div>
</div>
"""
st.markdown(clean_html(header_html), unsafe_allow_html=True)

# 4. System Health & Dual-Mode Status Banner
is_mysql = st.session_state.get("db_connected", False)
active_mode = st.session_state.get("active_mode", "demo")

col_mode1, col_mode2 = st.columns([3, 1])

with col_mode1:
    if active_mode == "demo":
        st.info(
            "💡 **Built-in Olist Demo Mode Active:** Real-world Brazilian E-Commerce dataset is pre-loaded and ready for immediate recruiter exploration. All metrics are calculated dynamically.",
            icon="ℹ️"
        )
    elif active_mode == "mysql":
        if is_mysql:
            st.success(f"🟢 **Connected to Live MySQL Database:** {st.session_state.get('db_message')}", icon="✅")
        else:
            st.error(
                f"🔴 **MySQL Offline / Unreachable:** {st.session_state.get('db_message')}. To connect live MySQL, verify credentials in `.env` or click 'Switch to Demo Mode'.",
                icon="⚠️"
            )
    else:
        st.info(f"📁 **Custom Dataset Mode:** Active file `{st.session_state.get('uploaded_filename')}` loaded.", icon="📊")

with col_mode2:
    if active_mode != "demo":
        if st.button("Switch to Demo Mode", use_container_width=True):
            switch_mode("demo")
            st.rerun()
    elif is_mysql:
        if st.button("Connect Live MySQL", use_container_width=True):
            switch_mode("mysql")
            st.rerun()

# Check for empty filtered data
if filtered_df is None or filtered_df.empty:
    st.warning("⚠️ No records match the active global filter selection. Please broaden your date range, state, or category filters in the sidebar.")
    st.stop()

# 5. Calculate Real Dynamic KPIs
kpis = calculate_executive_kpis(filtered_df)

# 6. Executive KPI Dashboard Preview
st.markdown("### 📊 Executive Performance Overview")

kpi_cols1 = st.columns(4)
with kpi_cols1[0]:
    delta_str = format_percent(kpis.revenue_growth_pct, show_sign=True) if kpis.revenue_growth_pct is not None else None
    delta_pos = (kpis.revenue_growth_pct >= 0) if kpis.revenue_growth_pct is not None else None
    st.markdown(
        render_kpi_card("Gross Revenue (GMV)", format_currency(kpis.total_revenue), delta_str, delta_pos, "Delivered merchandise order volume"),
        unsafe_allow_html=True
    )
with kpi_cols1[1]:
    ord_delta_str = format_percent(kpis.orders_growth_pct, show_sign=True) if kpis.orders_growth_pct is not None else None
    ord_delta_pos = (kpis.orders_growth_pct >= 0) if kpis.orders_growth_pct is not None else None
    st.markdown(
        render_kpi_card("Total Orders", format_number(kpis.total_orders), ord_delta_str, ord_delta_pos, "Total order records within active filter"),
        unsafe_allow_html=True
    )
with kpi_cols1[2]:
    st.markdown(
        render_kpi_card("Unique Customers", format_number(kpis.unique_customers), tooltip="Distinct customer entities"),
        unsafe_allow_html=True
    )
with kpi_cols1[3]:
    aov_delta = format_percent(kpis.aov_growth_pct, show_sign=True) if kpis.aov_growth_pct is not None else None
    st.markdown(
        render_kpi_card("Average Order Value", format_currency(kpis.average_order_value), aov_delta, (kpis.aov_growth_pct >= 0 if kpis.aov_growth_pct else None), "Revenue divided by delivered orders"),
        unsafe_allow_html=True
    )

kpi_cols2 = st.columns(4)
with kpi_cols2[0]:
    st.markdown(
        render_kpi_card("Repeat Buyer Rate", format_percent(kpis.repeat_customer_rate), tooltip="Customers with > 1 completed order"),
        unsafe_allow_html=True
    )
with kpi_cols2[1]:
    st.markdown(
        render_kpi_card("Avg Review Score", f"{kpis.average_review_score:.2f} / 5.0", tooltip="Verified customer ratings across orders"),
        unsafe_allow_html=True
    )
with kpi_cols2[2]:
    st.markdown(
        render_kpi_card("Delivered Order Rate", format_percent(kpis.delivered_order_rate), tooltip="Delivered orders over total order attempts"),
        unsafe_allow_html=True
    )
with kpi_cols2[3]:
    st.markdown(
        render_kpi_card("Avg Delivery Speed", f"{kpis.average_delivery_days:.1f} Days", tooltip="Transit days from purchase to delivery"),
        unsafe_allow_html=True
    )

# 7. Architecture & Analytics Module Navigation Cards
st.markdown("---")
st.markdown("### 🧭 Explore Business Intelligence Modules")

m_col1, m_col2, m_col3, m_col4 = st.columns(4)

with m_col1:
    with st.container(border=True):
        st.markdown("<h4 style='color: #2563EB; margin: 0 0 6px 0; font-size: 16px;'>📈 1. Executive Overview</h4>", unsafe_allow_html=True)
        st.markdown("<p style='font-size: 13px; color: #475467; min-height: 52px; line-height: 1.4;'>C-suite metrics, growth trajectory, state distribution, and payment breakdown.</p>", unsafe_allow_html=True)
        st.page_link("pages/1_Executive_Overview.py", label="Open Executive Overview", icon="📈", use_container_width=True)

with m_col2:
    with st.container(border=True):
        st.markdown("<h4 style='color: #0D9488; margin: 0 0 6px 0; font-size: 16px;'>💰 2. Sales Intelligence</h4>", unsafe_allow_html=True)
        st.markdown("<p style='font-size: 13px; color: #475467; min-height: 52px; line-height: 1.4;'>Daily moving averages, category growth, and automated revenue decline detector.</p>", unsafe_allow_html=True)
        st.page_link("pages/2_Sales_Intelligence.py", label="Open Sales Intelligence", icon="💰", use_container_width=True)

with m_col3:
    with st.container(border=True):
        st.markdown("<h4 style='color: #4F46E5; margin: 0 0 6px 0; font-size: 16px;'>👥 3. Customer 360 & RFM</h4>", unsafe_allow_html=True)
        st.markdown("<p style='font-size: 13px; color: #475467; min-height: 52px; line-height: 1.4;'>Recency, Frequency, Monetary quintiles, CLV, and strategic playbooks.</p>", unsafe_allow_html=True)
        st.page_link("pages/3_Customer_360.py", label="Open Customer 360", icon="👥", use_container_width=True)

with m_col4:
    with st.container(border=True):
        st.markdown("<h4 style='color: #D97706; margin: 0 0 6px 0; font-size: 16px;'>📦 4. Products & Sellers</h4>", unsafe_allow_html=True)
        st.markdown("<p style='font-size: 13px; color: #475467; min-height: 52px; line-height: 1.4;'>Pareto 80/20 category curves, seller GMV, and merchant SLA compliance.</p>", unsafe_allow_html=True)
        st.page_link("pages/4_Product_Seller_Analytics.py", label="Open Products & Sellers", icon="📦", use_container_width=True)

st.markdown("<div style='height: 8px;'></div>", unsafe_allow_html=True)

m_col5, m_col6, m_col7, m_col8 = st.columns(4)

with m_col5:
    with st.container(border=True):
        st.markdown("<h4 style='color: #DC2626; margin: 0 0 6px 0; font-size: 16px;'>🚚 5. Logistics & Delivery</h4>", unsafe_allow_html=True)
        st.markdown("<p style='font-size: 13px; color: #475467; min-height: 52px; line-height: 1.4;'>Fulfillment funnels, on-time rates, regional delay maps, and review impact.</p>", unsafe_allow_html=True)
        st.page_link("pages/5_Operations_Analytics.py", label="Open Operations & Logistics", icon="🚚", use_container_width=True)

with m_col6:
    with st.container(border=True):
        st.markdown("<h4 style='color: #10B981; margin: 0 0 6px 0; font-size: 16px;'>💡 6. Insights & Recommendations</h4>", unsafe_allow_html=True)
        st.markdown("<p style='font-size: 13px; color: #475467; min-height: 52px; line-height: 1.4;'>Rule-based diagnostic engine inspecting actual data for prioritized strategic alerts.</p>", unsafe_allow_html=True)
        st.page_link("pages/6_Business_Insights.py", label="Open Business Insights", icon="💡", use_container_width=True)

with m_col7:
    with st.container(border=True):
        st.markdown("<h4 style='color: #7C3AED; margin: 0 0 6px 0; font-size: 16px;'>📤 7. Data Ingestion & Quality</h4>", unsafe_allow_html=True)
        st.markdown("<p style='font-size: 13px; color: #475467; min-height: 52px; line-height: 1.4;'>8-step CSV/Excel upload wizard with type profiling, quality audit, and schema mapping.</p>", unsafe_allow_html=True)
        st.page_link("pages/7_Data_Upload.py", label="Open Data Upload", icon="📤", use_container_width=True)

with m_col8:
    with st.container(border=True):
        st.markdown("<h4 style='color: #0284C7; margin: 0 0 6px 0; font-size: 16px;'>📄 8. Report Generator</h4>", unsafe_allow_html=True)
        st.markdown("<p style='font-size: 13px; color: #475467; min-height: 52px; line-height: 1.4;'>Export multi-tab Excel workbooks, raw CSV extracts, and printable executive HTML briefs.</p>", unsafe_allow_html=True)
        st.page_link("pages/8_Report_Generator.py", label="Open Report Generator", icon="📄", use_container_width=True)

# 8. Analytical Governance & Transparency Disclosure
st.markdown("---")
footer_html = """
<div style="background: #FFFFFF; border: 1px solid #EAECF0; border-radius: 10px; padding: 18px 24px; box-shadow: 0 1px 2px 0 rgba(16, 24, 40, 0.05);">
    <h4 style="color: #101828; margin: 0 0 8px 0; font-size: 14px; text-transform: uppercase; letter-spacing: 0.04em;">
        🛡️ Analytical Integrity & Methodology Standards
    </h4>
    <p style="color: #475467; font-size: 13px; margin: 0; line-height: 1.6;">
        <strong>No Fabricated Profits:</strong> Because the public Brazilian E-Commerce dataset by Olist does not track merchant Cost of Goods Sold (COGS), this system strictly reports verifiable Gross Merchandise Value (GMV), item prices, payment amounts, and freight fees. Metrics are never populated with random numbers. All recommendations distinguish between <em>Observed Fact</em>, <em>Possible Explanation</em>, and <em>Recommended Business Action</em>.
    </p>
</div>
"""
st.markdown(clean_html(footer_html), unsafe_allow_html=True)
