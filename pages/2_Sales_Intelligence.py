"""
BusinessPulse 360: Module 2 - Sales Intelligence & Velocity
Detailed sales performance, growth rate acceleration, category contribution,
and automated sales decline detection.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from src.utils.session import init_session_state, render_sidebar_filters
from src.analytics.sales import calculate_sales_trends
from src.utils.visualizer import apply_plotly_theme, render_kpi_card, render_module_header, clean_html, COLOR_PALETTE
from src.utils.formatting import format_currency, format_percent, format_number

st.set_page_config(page_title="Sales Intelligence | BusinessPulse 360", page_icon="💰", layout="wide")

init_session_state()
filtered_df, filters_applied = render_sidebar_filters()

# 1. Unified Enterprise Module Header
st.markdown(
    render_module_header(
        "💰 Sales Intelligence & Revenue Velocity",
        "Granular breakdown of transaction volume, periodic growth rates, basket sizes, and sales slump intervals.",
        "Revenue Analytics"
    ),
    unsafe_allow_html=True
)

# Empty state safeguard
if filtered_df is None or filtered_df.empty:
    st.warning("⚠️ No records match the active global filter selection. Please broaden your date range, state, or category filters in the sidebar.")
    st.stop()

sales_intel = calculate_sales_trends(filtered_df)

# 2. Summary Metrics
if not sales_intel.monthly_sales.empty:
    total_rev = sales_intel.monthly_sales["revenue"].sum()
    total_orders = sales_intel.monthly_sales["orders"].sum()
    latest_mom = sales_intel.monthly_sales["revenue_growth_pct"].iloc[-1] if len(sales_intel.monthly_sales) > 1 else 0.0
    latest_aov = sales_intel.monthly_sales["aov"].iloc[-1]
else:
    total_rev, total_orders, latest_mom, latest_aov = 0.0, 0, 0.0, 0.0

col1, col2, col3, col4 = st.columns(4)
with col1:
    st.markdown(render_kpi_card("Total Sales GMV", format_currency(total_rev), tooltip="Sum of monthly delivered revenue"), unsafe_allow_html=True)
with col2:
    st.markdown(render_kpi_card("Order Volume", format_number(total_orders), tooltip="Completed order records"), unsafe_allow_html=True)
with col3:
    st.markdown(
        render_kpi_card("Latest MoM Growth", format_percent(latest_mom, show_sign=True), delta=format_percent(latest_mom, show_sign=True), delta_is_positive=(latest_mom >= 0), tooltip="Month-over-month growth rate"),
        unsafe_allow_html=True
    )
with col4:
    st.markdown(render_kpi_card("Latest Month AOV", format_currency(latest_aov), tooltip="Average order value in most recent period"), unsafe_allow_html=True)

st.markdown("---")

# 3. Automated Sales Decline Detection Banner
st.subheader("⚠️ Automated Sales Decline Detector")
if sales_intel.decline_periods:
    st.warning(f"Detected {len(sales_intel.decline_periods)} periods experiencing sharp MoM revenue contractions (>10% drop):")
    cols_decline = st.columns(min(len(sales_intel.decline_periods), 3))
    for i, drop in enumerate(sales_intel.decline_periods[:3]):
        with cols_decline[i]:
            card_html = f"""
            <div style="background: #FFFFFF; border: 1px solid #FECDD3; border-left: 4px solid #EF4444; border-radius: 10px; padding: 14px 16px; margin-bottom: 10px; box-shadow: 0 1px 3px 0 rgba(16, 24, 40, 0.05);">
                <div style="color: #9F1239; font-weight: 700; font-size: 13px;">Period: {drop.period}</div>
                <div style="color: #DC2626; font-size: 20px; font-weight: 800; margin: 4px 0;">{drop.drop_pct:.1f}% Drop</div>
                <div style="color: #475467; font-size: 12px;">Revenue dropped from ${drop.previous_value:,.2f} to ${drop.current_value:,.2f}</div>
            </div>
            """
            st.markdown(clean_html(card_html), unsafe_allow_html=True)
else:
    st.success("✅ Consistent revenue stability: No monthly revenue contractions exceeding 10% detected in active date range.")

st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)

# 4. Time Series Views: Daily with 7-Day Moving Average & Weekly Trends
tab_daily, tab_monthly, tab_weekly = st.tabs(["📅 Daily Trends (7-Day Rolling Avg)", "📆 Monthly Growth Rates", "📊 Weekly Velocity"])

with tab_daily:
    if not sales_intel.daily_sales.empty:
        fig_daily = go.Figure()
        fig_daily.add_trace(go.Bar(
            x=sales_intel.daily_sales["order_date"],
            y=sales_intel.daily_sales["revenue"],
            name="Daily Revenue ($)",
            marker_color="rgba(37, 99, 235, 0.45)"  # Soft Royal Blue
        ))
        fig_daily.add_trace(go.Scatter(
            x=sales_intel.daily_sales["order_date"],
            y=sales_intel.daily_sales["moving_avg_7d"],
            mode="lines",
            name="7-Day Moving Average",
            line=dict(color="#14B8A6", width=3)  # Teal Accent
        ))
        apply_plotly_theme(fig_daily)
        fig_daily.update_layout(title="Daily Sales & 7-Day Moving Average Overlay", yaxis_title="Revenue ($)", xaxis_title="Date", height=380)
        st.plotly_chart(fig_daily, use_container_width=True)
    else:
        st.info("No daily records available.")

with tab_monthly:
    if not sales_intel.monthly_sales.empty:
        fig_growth = go.Figure()
        fig_growth.add_trace(go.Scatter(
            x=sales_intel.monthly_sales["year_month"],
            y=sales_intel.monthly_sales["revenue_growth_pct"],
            mode="lines+markers",
            name="MoM Revenue Growth (%)",
            line=dict(color="#14B8A6", width=3),  # Teal
            marker=dict(size=8, color="#0D9488")
        ))
        fig_growth.add_trace(go.Scatter(
            x=sales_intel.monthly_sales["year_month"],
            y=sales_intel.monthly_sales["order_growth_pct"],
            mode="lines+markers",
            name="MoM Order Growth (%)",
            line=dict(color="#2563EB", width=2.5, dash="dash"),  # Royal Blue
            marker=dict(size=6)
        ))
        apply_plotly_theme(fig_growth)
        fig_growth.update_layout(title="Month-over-Month (MoM) Growth Acceleration (%)", yaxis_title="Growth Rate (%)", xaxis_title="Month", height=360)
        st.plotly_chart(fig_growth, use_container_width=True)

        st.dataframe(
            sales_intel.monthly_sales.rename(columns={
                "year_month": "Month",
                "revenue": "Revenue ($)",
                "orders": "Orders Placed",
                "aov": "AOV ($)",
                "revenue_growth_pct": "Revenue Growth (%)",
                "order_growth_pct": "Order Growth (%)"
            })[["Month", "Revenue ($)", "Orders Placed", "AOV ($)", "Revenue Growth (%)", "Order Growth (%)"]],
            use_container_width=True
        )

        st.download_button(
            label="⬇️ Export Monthly Sales Trends (CSV)",
            data=sales_intel.monthly_sales.to_csv(index=False).encode("utf-8"),
            file_name="monthly_sales_trends.csv",
            mime="text/csv",
            use_container_width=True
        )
    else:
        st.info("No monthly data available.")

with tab_weekly:
    if not sales_intel.weekly_sales.empty:
        fig_week = px.bar(
            sales_intel.weekly_sales,
            x="year_week",
            y="revenue",
            color="orders",
            title="Weekly Revenue Velocity & Order Concentration",
            labels={"year_week": "Calendar Week", "revenue": "Weekly Revenue ($)", "orders": "Orders"},
            color_continuous_scale="Blues"
        )
        apply_plotly_theme(fig_week)
        fig_week.update_layout(yaxis_title="Weekly Revenue ($)", xaxis_title="Calendar Week", height=380)
        st.plotly_chart(fig_week, use_container_width=True)
    else:
        st.info("No weekly data available.")

st.markdown("---")

# 5. Top 10 vs Bottom 10 Product Categories
col_top, col_bot = st.columns(2)

with col_top:
    st.subheader("🏆 Top 10 Performing Categories")
    if not sales_intel.top_categories.empty:
        fig_top = px.bar(
            sales_intel.top_categories.sort_values("revenue", ascending=True),
            x="revenue",
            y="category_name",
            orientation="h",
            color="revenue",
            color_continuous_scale="Blues",
            labels={"revenue": "Revenue ($)", "category_name": "Category"}
        )
        apply_plotly_theme(fig_top)
        fig_top.update_layout(showlegend=False, coloraxis_showscale=False, yaxis_title="", height=380)
        st.plotly_chart(fig_top, use_container_width=True)
    else:
        st.info("Category data unavailable.")

with col_bot:
    st.subheader("📉 Bottom 10 Underperforming Categories")
    if not sales_intel.bottom_categories.empty:
        fig_bot = px.bar(
            sales_intel.bottom_categories.sort_values("revenue", ascending=True),
            x="revenue",
            y="category_name",
            orientation="h",
            color="revenue",
            color_continuous_scale="Reds",
            labels={"revenue": "Revenue ($)", "category_name": "Category"}
        )
        apply_plotly_theme(fig_bot)
        fig_bot.update_layout(showlegend=False, coloraxis_showscale=False, yaxis_title="", height=380)
        st.plotly_chart(fig_bot, use_container_width=True)
    else:
        st.info("Category data unavailable.")

# 6. Technical SQL Showcase Expander
with st.expander("💻 View SQL Query: CTE & LAG() Window Function for MoM Growth"):
    st.code(
        """
WITH monthly_metrics AS (
    SELECT 
        DATE_FORMAT(o.order_purchase_timestamp, '%Y-%m') AS sales_month,
        COUNT(DISTINCT o.order_id) AS total_orders,
        ROUND(SUM(oi.price), 2) AS gross_revenue,
        ROUND(SUM(oi.price) / COUNT(DISTINCT o.order_id), 2) AS aov
    FROM orders o
    INNER JOIN order_items oi ON o.order_id = oi.order_id
    WHERE o.order_status = 'delivered'
    GROUP BY DATE_FORMAT(o.order_purchase_timestamp, '%Y-%m')
)
SELECT 
    sales_month,
    total_orders,
    gross_revenue,
    aov,
    LAG(gross_revenue, 1) OVER (ORDER BY sales_month) AS prev_month_revenue,
    ROUND(
        (gross_revenue - LAG(gross_revenue, 1) OVER (ORDER BY sales_month)) 
        / LAG(gross_revenue, 1) OVER (ORDER BY sales_month) * 100, 
        2
    ) AS mom_growth_pct
FROM monthly_metrics
ORDER BY sales_month ASC;
        """,
        language="sql"
    )
    st.caption("Demonstrates Common Table Expressions (CTE), dynamic date formatting, and the LAG() window function to calculate month-over-month growth.")
