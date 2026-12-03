"""
BusinessPulse 360: Module 1 - Executive Business Overview
C-Level strategic dashboard presenting top-line revenue, order volumes,
customer economics, and fulfillment health with period-over-period deltas.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from src.utils.session import init_session_state, render_sidebar_filters
from src.analytics.kpis import calculate_executive_kpis
from src.analytics.sales import calculate_sales_trends
from src.utils.visualizer import (
    render_kpi_card, render_module_header, clean_html, apply_plotly_theme
)
from src.utils.formatting import format_currency, format_percent, format_number

st.set_page_config(page_title="Executive Overview | BusinessPulse 360", page_icon="📈", layout="wide")

init_session_state()
filtered_df, filters_applied = render_sidebar_filters()

# 1. Unified Enterprise Module Header
st.markdown(
    render_module_header(
        "📈 Executive Business Overview",
        "High-level strategic decision dashboard tracking enterprise revenue velocity, customer retention, and fulfillment SLAs.",
        "C-Suite Analytics"
    ),
    unsafe_allow_html=True
)

# Empty state safeguard
if filtered_df is None or filtered_df.empty:
    st.warning("⚠️ No records match the active global filter selection. Please broaden your date range, state, or category filters in the sidebar.")
    st.stop()

# 2. Compute dynamic KPIs
kpis = calculate_executive_kpis(filtered_df)
sales_intel = calculate_sales_trends(filtered_df)

# 3. Executive KPI Cards with Period-over-Period Deltas
col1, col2, col3, col4 = st.columns(4)

with col1:
    delta_str = format_percent(kpis.revenue_growth_pct, show_sign=True) if kpis.revenue_growth_pct is not None else None
    delta_pos = (kpis.revenue_growth_pct >= 0) if kpis.revenue_growth_pct is not None else None
    st.markdown(
        render_kpi_card("Total Revenue (GMV)", format_currency(kpis.total_revenue), delta_str, delta_pos, "Gross sales value of delivered orders"),
        unsafe_allow_html=True
    )

with col2:
    ord_delta = format_percent(kpis.orders_growth_pct, show_sign=True) if kpis.orders_growth_pct is not None else None
    ord_pos = (kpis.orders_growth_pct >= 0) if kpis.orders_growth_pct is not None else None
    st.markdown(
        render_kpi_card("Total Orders", format_number(kpis.total_orders), ord_delta, ord_pos, "Completed order transactions"),
        unsafe_allow_html=True
    )

with col3:
    st.markdown(
        render_kpi_card("Unique Customers", format_number(kpis.unique_customers), tooltip="Distinct customer entities"),
        unsafe_allow_html=True
    )

with col4:
    aov_delta = format_percent(kpis.aov_growth_pct, show_sign=True) if kpis.aov_growth_pct is not None else None
    st.markdown(
        render_kpi_card("Average Order Value (AOV)", format_currency(kpis.average_order_value), aov_delta, (kpis.aov_growth_pct >= 0 if kpis.aov_growth_pct else None), "Gross revenue divided by total delivered orders"),
        unsafe_allow_html=True
    )

col5, col6, col7, col8 = st.columns(4)

with col5:
    st.markdown(
        render_kpi_card("Repeat Customer Rate", format_percent(kpis.repeat_customer_rate), tooltip="Percentage of customers with > 1 completed order"),
        unsafe_allow_html=True
    )

with col6:
    st.markdown(
        render_kpi_card("Customer Rating", f"{kpis.average_review_score:.2f} / 5.0", tooltip="Average verified review score across delivered orders"),
        unsafe_allow_html=True
    )

with col7:
    st.markdown(
        render_kpi_card("Delivered SLA Rate", format_percent(kpis.delivered_order_rate), tooltip="Orders successfully delivered to customers"),
        unsafe_allow_html=True
    )

with col8:
    st.markdown(
        render_kpi_card("Avg Delivery Speed", f"{kpis.average_delivery_days:.1f} Days", tooltip="Average calendar days between purchase and delivery"),
        unsafe_allow_html=True
    )

st.markdown("---")

# 4. Trajectory Trends (Monthly Revenue & Order Count)
chart_col1, chart_col2 = st.columns(2)

with chart_col1:
    st.subheader("Monthly Gross Revenue Trajectory")
    if not sales_intel.monthly_sales.empty:
        fig_rev = go.Figure()
        fig_rev.add_trace(go.Bar(
            x=sales_intel.monthly_sales["year_month"],
            y=sales_intel.monthly_sales["revenue"],
            name="Gross Revenue",
            marker_color="#2563EB"  # Royal Blue
        ))
        apply_plotly_theme(fig_rev)
        fig_rev.update_layout(yaxis_title="Revenue ($)", xaxis_title="Month", height=380)
        st.plotly_chart(fig_rev, use_container_width=True)
    else:
        st.info("No monthly sales data available for selected scope.")

with chart_col2:
    st.subheader("Order Volume & Active Customers")
    if not sales_intel.monthly_sales.empty:
        fig_ord = go.Figure()
        fig_ord.add_trace(go.Scatter(
            x=sales_intel.monthly_sales["year_month"],
            y=sales_intel.monthly_sales["orders"],
            mode="lines+markers",
            name="Orders Placed",
            line=dict(color="#2563EB", width=3)
        ))
        fig_ord.add_trace(go.Scatter(
            x=sales_intel.monthly_sales["year_month"],
            y=sales_intel.monthly_sales["unique_customers"],
            mode="lines",
            name="Active Customers",
            line=dict(color="#14B8A6", width=2.5, dash="dot")  # Teal Accent
        ))
        apply_plotly_theme(fig_ord)
        fig_ord.update_layout(yaxis_title="Count", xaxis_title="Month", height=380)
        st.plotly_chart(fig_ord, use_container_width=True)
    else:
        st.info("No order trajectory data available.")

# 5. Market Composition: Top Categories & Geographic Revenue
cat_col, geo_col = st.columns(2)

with cat_col:
    st.subheader("Top 8 Product Categories by Revenue")
    if not sales_intel.top_categories.empty:
        top8 = sales_intel.top_categories.head(8).sort_values("revenue", ascending=True)
        fig_cat = px.bar(
            top8,
            x="revenue",
            y="category_name",
            orientation="h",
            color="revenue",
            color_continuous_scale="Blues",
            labels={"revenue": "Revenue ($)", "category_name": "Category"}
        )
        apply_plotly_theme(fig_cat)
        fig_cat.update_layout(showlegend=False, coloraxis_showscale=False, yaxis_title="", height=380)
        st.plotly_chart(fig_cat, use_container_width=True)
    else:
        st.info("Category breakdown not available.")

with geo_col:
    st.subheader("Revenue by Customer State")
    if not sales_intel.sales_by_state.empty:
        top_states = sales_intel.sales_by_state.head(8)
        fig_state = px.pie(
            top_states,
            names="customer_state",
            values="revenue",
            hole=0.5,
            color_discrete_sequence=px.colors.sequential.Blues_r
        )
        apply_plotly_theme(fig_state)
        fig_state.update_layout(height=380)
        st.plotly_chart(fig_state, use_container_width=True)
    else:
        st.info("Geographic data not available.")

# 6. Payment Methods & KPI Definitions
pay_col, metric_def_col = st.columns(2)

with pay_col:
    st.subheader("Payment Method Adoption")
    if not sales_intel.payment_method_breakdown.empty:
        fig_pay = px.bar(
            sales_intel.payment_method_breakdown,
            x="payment_type",
            y="total_value",
            color="payment_type",
            labels={"payment_type": "Payment Method", "total_value": "Total Processed ($)"},
            color_discrete_sequence=["#2563EB", "#14B8A6", "#6366F1", "#F59E0B"]
        )
        apply_plotly_theme(fig_pay)
        fig_pay.update_layout(showlegend=False, xaxis_title="Payment Method", yaxis_title="Processed GMV ($)", height=340)
        st.plotly_chart(fig_pay, use_container_width=True)
    else:
        st.info("Payment records not available.")

with metric_def_col:
    st.subheader("📋 KPI Definitions & Methodological Standards")
    kpi_defs_html = """
    <div style="background: #FFFFFF; border: 1px solid #EAECF0; border-radius: 10px; padding: 18px 22px; font-size: 13px; line-height: 1.7; box-shadow: 0 1px 3px 0 rgba(16, 24, 40, 0.05); height: 340px; box-sizing: border-box; overflow-y: auto;">
        <p style="margin: 4px 0;"><strong style="color: #2563EB;">• Total Revenue (GMV):</strong> Dynamic summation of line-item prices for completed (<code>delivered</code>) customer orders. Excludes cancelled and unfulfilled records.</p>
        <p style="margin: 4px 0;"><strong style="color: #2563EB;">• Average Order Value (AOV):</strong> Total Revenue ÷ Total Unique Delivered Orders. Reflects baseline basket purchasing power.</p>
        <p style="margin: 4px 0;"><strong style="color: #2563EB;">• Repeat Customer Rate:</strong> Ratio of customers with two or more completed orders over total unique customers in active date scope.</p>
        <p style="margin: 4px 0;"><strong style="color: #2563EB;">• Delivered Order Rate:</strong> Completed delivered shipments divided by total recorded orders.</p>
        <p style="margin: 4px 0;"><strong style="color: #2563EB;">• Average Delivery Speed:</strong> Mean elapsed duration in calendar days between <code>order_purchase_timestamp</code> and <code>order_delivered_customer_date</code>.</p>
    </div>
    """
    st.markdown(clean_html(kpi_defs_html), unsafe_allow_html=True)

st.markdown("---")

# 7. Interactive Executive Drill-Down & Quick Export
st.subheader("🔍 Executive Transaction Ledger & Quick Export")
d_col1, d_col2 = st.columns([3, 1])

with d_col1:
    st.caption(f"Showing sample records from active scope ({len(filtered_df):,} matching orders).")

with d_col2:
    csv_bytes = filtered_df.head(1000).to_csv(index=False).encode("utf-8")
    st.download_button(
        label="⬇️ Export Executive Slice (CSV)",
        data=csv_bytes,
        file_name="executive_overview_export.csv",
        mime="text/csv",
        use_container_width=True
    )

display_cols = [c for c in ["order_id", "order_status", "order_purchase_timestamp", "customer_state", "category_name", "total_price", "total_freight", "payment_type", "review_score"] if c in filtered_df.columns]
st.dataframe(filtered_df[display_cols].head(50), use_container_width=True)
