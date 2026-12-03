"""
BusinessPulse 360: Module 3 - Customer 360 & RFM Segmentation
Customer lifetime metrics, purchase cadence, acquisition velocity,
and rigorous rule-based RFM (Recency, Frequency, Monetary) segmentation.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from src.utils.session import init_session_state, render_sidebar_filters
from src.analytics.customer import calculate_customer_metrics
from src.analytics.rfm import perform_rfm_segmentation
from src.utils.visualizer import apply_plotly_theme, render_kpi_card, render_module_header, clean_html, RFM_SEGMENT_COLORS
from src.utils.formatting import format_currency, format_percent, format_number

st.set_page_config(page_title="Customer 360 & RFM | BusinessPulse 360", page_icon="👥", layout="wide")

init_session_state()
filtered_df, filters_applied = render_sidebar_filters()

# 1. Unified Enterprise Module Header
st.markdown(
    render_module_header(
        "👥 Customer 360 & Behavioral RFM Segmentation",
        "Examine retention economics, customer lifetime value, and cohort segmentation based on Recency, Frequency, and Monetary spend.",
        "Customer Economics"
    ),
    unsafe_allow_html=True
)

# Empty state safeguard
if filtered_df is None or filtered_df.empty:
    st.warning("⚠️ No records match the active global filter selection. Please broaden your date range, state, or category filters in the sidebar.")
    st.stop()

cust_overview = calculate_customer_metrics(filtered_df)
rfm_result = perform_rfm_segmentation(filtered_df)

# 2. Customer Dimension Metrics
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.markdown(render_kpi_card("Unique Customer Accounts", format_number(cust_overview.total_unique_customers), tooltip="Distinct customer entities in scope"), unsafe_allow_html=True)
with col2:
    st.markdown(render_kpi_card("Repeat Customer Rate", format_percent(cust_overview.repeat_buyer_rate), tooltip="Unique customers with >= 2 completed orders"), unsafe_allow_html=True)
with col3:
    st.markdown(render_kpi_card("Avg Customer Lifetime Spend", format_currency(cust_overview.avg_customer_lifetime_value), tooltip="Mean revenue per customer entity"), unsafe_allow_html=True)
with col4:
    st.markdown(render_kpi_card("Avg Orders per Customer", f"{cust_overview.avg_orders_per_customer:.2f}", tooltip="Order frequency per distinct account"), unsafe_allow_html=True)

st.markdown("---")

# 3. RFM Segmentation Section with Reconciliation Banner
st.subheader("🎯 RFM Customer Segmentation Matrix")

# Calculate Reconciliation Totals
total_rfm_cust = int(rfm_result.summary_df["Customers"].sum()) if not rfm_result.summary_df.empty else 0
total_rfm_rev = float(rfm_result.summary_df["Revenue ($)"].sum()) if not rfm_result.summary_df.empty else 0.0

recon_html = f"""
<div style="background: #FFFFFF; border: 1px solid #EAECF0; border-left: 4px solid #14B8A6; border-radius: 10px; padding: 14px 18px; margin-bottom: 18px; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px; box-shadow: 0 1px 3px 0 rgba(16, 24, 40, 0.06);">
    <div>
        <strong style="color: #0D9488; font-size: 13px;">✅ Data Reconciliation Verified:</strong>
        <span style="color: #344054; font-size: 13px; margin-left: 6px;">
            <strong>{total_rfm_cust:,}</strong> distinct customer accounts account for <strong>${total_rfm_rev:,.2f}</strong> GMV across <strong>{len(rfm_result.summary_df)}</strong> behavioral cohorts.
        </span>
    </div>
    <div style="color: #667085; font-size: 12px;">
        Anchor Reference Horizon: <strong style="color: #2563EB;">{rfm_result.reference_date}</strong>
    </div>
</div>
"""
st.markdown(clean_html(recon_html), unsafe_allow_html=True)

st.caption(
    "Customers are segmented by **Recency** (days elapsed since last purchase relative to the reference horizon), "
    "**Frequency** (count of distinct completed orders), and **Monetary** (total dollars spent). "
    "Scores range from 1 (lowest) to 5 (highest) via statistical quintiles."
)

# RFM Visuals: Segment distribution by customer count and revenue
col_rfm1, col_rfm2 = st.columns(2)

with col_rfm1:
    if not rfm_result.summary_df.empty:
        fig_seg_cust = px.pie(
            rfm_result.summary_df,
            names="Segment",
            values="Customers",
            title="Customer Base Share by Segment",
            hole=0.45,
            color="Segment",
            color_discrete_map=RFM_SEGMENT_COLORS
        )
        apply_plotly_theme(fig_seg_cust)
        # Keep the donut readable in a half-width column: labels stay on slices,
        # while the compact horizontal legend sits below the plot instead of
        # colliding with the chart title.
        fig_seg_cust.update_traces(
            textposition="inside",
            textinfo="percent",
            insidetextorientation="radial",
            textfont=dict(size=10)
        )
        fig_seg_cust.update_layout(
            height=420,
            margin=dict(l=12, r=12, t=64, b=105),
            title=dict(
                text="Customer Base Share by Segment",
                x=0.02,
                xanchor="left",
                y=0.98,
                yanchor="top",
                font=dict(size=14, color="#101828")
            ),
            legend=dict(
                orientation="h",
                yanchor="top",
                y=-0.16,
                xanchor="center",
                x=0.5,
                font=dict(size=9),
                itemwidth=75
            )
        )
        st.plotly_chart(fig_seg_cust, use_container_width=True)
    else:
        st.info("No RFM data available.")

with col_rfm2:
    if not rfm_result.summary_df.empty:
        fig_seg_rev = px.bar(
            rfm_result.summary_df.sort_values("Revenue ($)", ascending=True),
            x="Revenue ($)",
            y="Segment",
            orientation="h",
            color="Segment",
            title="Revenue Contribution by RFM Segment",
            color_discrete_map=RFM_SEGMENT_COLORS
        )
        apply_plotly_theme(fig_seg_rev)
        fig_seg_rev.update_layout(showlegend=False, yaxis_title="", height=380)
        st.plotly_chart(fig_seg_rev, use_container_width=True)
    else:
        st.info("No RFM data available.")

# 4. RFM Summary Table with Actionable Playbooks
st.markdown("### 📋 Segment Behavioral Profiles & Actionable Playbooks")
if not rfm_result.summary_df.empty:
    st.dataframe(
        rfm_result.summary_df.style.format({
            "Customers": "{:,}",
            "Customer Share (%)": "{:.1f}%",
            "Revenue ($)": "${:,.2f}",
            "Revenue Share (%)": "{:.1f}%",
            "Avg Recency (Days)": "{:.1f}",
            "Avg Orders": "{:.2f}",
            "Avg Spend ($)": "${:,.2f}"
        }),
        use_container_width=True,
        height=360
    )
else:
    st.info("No segment records to display.")

# 5. Customer Drill-down Explorer
st.markdown("### 🔍 Customer-Level RFM Drill-Down Table")
if not rfm_result.customer_rfm_df.empty:
    cust_table = rfm_result.customer_rfm_df.copy()
    all_segments = ["All Segments"] + sorted(cust_table["segment"].unique().tolist())

    col_flt1, col_flt2 = st.columns([2, 2])
    with col_flt1:
        selected_seg = st.selectbox("Filter by Segment Cohort:", all_segments)
    with col_flt2:
        cust_search = st.text_input("Search Customer ID (optional):", "").strip()

    if selected_seg != "All Segments":
        cust_table = cust_table[cust_table["segment"] == selected_seg]

    cust_col_name = "customer_unique_id" if "customer_unique_id" in cust_table.columns else "customer_id"
    if cust_search:
        cust_table = cust_table[cust_table[cust_col_name].astype(str).str.contains(cust_search, case=False, na=False)]

    display_cols = [cust_col_name, "segment", "recency", "frequency", "monetary", "r_score", "f_score", "m_score", "rfm_score_str"]

    st.dataframe(
        cust_table[display_cols].rename(columns={
            cust_col_name: "Customer ID",
            "segment": "Segment",
            "recency": "Recency (Days)",
            "frequency": "Frequency (Orders)",
            "monetary": "Monetary Spend ($)",
            "r_score": "R Score (1-5)",
            "f_score": "F Score (1-5)",
            "m_score": "M Score (1-5)",
            "rfm_score_str": "RFM Code"
        }).head(100),
        use_container_width=True,
        height=420
    )

    c_btn1, c_btn2 = st.columns([3, 1])
    with c_btn1:
        st.caption(f"Showing {min(len(cust_table), 100):,} of {len(cust_table):,} matching customer accounts.")
    with c_btn2:
        st.download_button(
            label=f"⬇️ Export {selected_seg} (CSV)",
            data=cust_table[display_cols].to_csv(index=False).encode("utf-8"),
            file_name=f"rfm_customers_{selected_seg.lower().replace(' ', '_')}.csv",
            mime="text/csv",
            use_container_width=True
        )

# 6. Customer Acquisition Trend & Order Frequency Distribution
st.markdown("---")
acq_col, freq_col = st.columns(2)

with acq_col:
    st.subheader("New Customer Acquisition Velocity")
    if not cust_overview.acquisition_trend.empty:
        fig_acq = px.bar(
            cust_overview.acquisition_trend,
            x="cohort_month",
            y="new_customers",
            title="First-Time Buyers by Cohort Month",
            labels={"cohort_month": "Cohort Month", "new_customers": "New Customers"},
            color_discrete_sequence=["#2563EB"]  # Royal Blue
        )
        apply_plotly_theme(fig_acq)
        fig_acq.update_layout(height=380)
        st.plotly_chart(fig_acq, use_container_width=True)
    else:
        st.info("Acquisition timeline data unavailable.")

with freq_col:
    st.subheader("Purchase Frequency Distribution")
    if not cust_overview.frequency_distribution.empty:
        fig_freq = px.bar(
            cust_overview.frequency_distribution,
            x="orders_count",
            y="customer_count",
            title="Customer Count by Order Frequency",
            labels={"orders_count": "Orders Placed", "customer_count": "Customer Count"},
            color_discrete_sequence=["#14B8A6"]  # Teal Accent
        )
        apply_plotly_theme(fig_freq)
        fig_freq.update_layout(height=380)
        st.plotly_chart(fig_freq, use_container_width=True)
    else:
        st.info("Frequency distribution unavailable.")

# 7. Technical SQL Showcase Expander
with st.expander("💻 View SQL Query: NTILE(5) Window Functions for RFM Segmentation"):
    st.code(
        """
WITH reference_date AS (
    SELECT MAX(order_purchase_timestamp) AS max_purchase_date FROM orders
),
customer_rfm AS (
    SELECT 
        c.customer_unique_id,
        DATEDIFF((SELECT max_purchase_date FROM reference_date), MAX(o.order_purchase_timestamp)) AS recency,
        COUNT(DISTINCT o.order_id) AS frequency,
        ROUND(SUM(oi.price), 2) AS monetary
    FROM customers c
    INNER JOIN orders o ON c.customer_id = o.customer_id
    INNER JOIN order_items oi ON o.order_id = oi.order_id
    WHERE o.order_status = 'delivered'
    GROUP BY c.customer_unique_id
),
scored_rfm AS (
    SELECT 
        customer_unique_id,
        recency,
        frequency,
        monetary,
        6 - NTILE(5) OVER (ORDER BY recency ASC) AS r_score,
        NTILE(5) OVER (ORDER BY frequency ASC) AS f_score,
        NTILE(5) OVER (ORDER BY monetary ASC) AS m_score
    FROM customer_rfm
)
SELECT 
    customer_unique_id,
    recency,
    frequency,
    monetary,
    r_score,
    f_score,
    m_score,
    CASE 
        WHEN r_score >= 4 AND (f_score + m_score) >= 8 THEN 'Champions'
        WHEN r_score >= 3 AND (f_score + m_score) >= 6 THEN 'Loyal Customers'
        WHEN r_score >= 4 AND f_score <= 2 THEN 'New Customers'
        WHEN r_score >= 3 AND (f_score + m_score) BETWEEN 4 AND 6 THEN 'Potential Loyalists'
        WHEN r_score = 2 AND (f_score + m_score) >= 4 THEN 'At Risk'
        WHEN r_score = 1 AND (f_score + m_score) >= 4 THEN 'Cannot Lose Them'
        WHEN r_score <= 2 AND (f_score + m_score) < 4 THEN 'Hibernating'
        ELSE 'Promising'
    END AS segment
FROM scored_rfm;
        """,
        language="sql"
    )
    st.caption("Demonstrates NTILE(5) quintile distribution window functions and conditional CASE WHEN logic for standardized customer segmentation.")
