"""
BusinessPulse 360: Module 5 - Delivery & Operational Analytics
Fulfillment funnels, carrier SLA adherence, geographic delivery delays,
and customer rating correlation analysis.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from src.utils.session import init_session_state, render_sidebar_filters
from src.analytics.delivery import calculate_delivery_metrics
from src.utils.visualizer import apply_plotly_theme, render_kpi_card, render_module_header, clean_html, COLOR_PALETTE
from src.utils.formatting import format_currency, format_percent, format_number

st.set_page_config(page_title="Operations & Logistics | BusinessPulse 360", page_icon="🚚", layout="wide")

init_session_state()
filtered_df, filters_applied = render_sidebar_filters()

# 1. Unified Enterprise Module Header
st.markdown(
    render_module_header(
        "🚚 Delivery & Operational Logistics",
        "Monitor order fulfillment lifecycles, transit variances, state-level logistics SLAs, and customer satisfaction correlations.",
        "Operations SLA"
    ),
    unsafe_allow_html=True
)

# Empty state safeguard
if filtered_df is None or filtered_df.empty:
    st.warning("⚠️ No records match the active global filter selection. Please broaden your date range, state, or category filters in the sidebar.")
    st.stop()

delivery_intel = calculate_delivery_metrics(filtered_df)

# 2. Operational KPI Metric Cards
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.markdown(
        render_kpi_card("On-Time Delivery Rate", format_percent(delivery_intel.on_time_rate_pct), delta=f"{delivery_intel.on_time_rate_pct:.1f}%", delta_is_positive=(delivery_intel.on_time_rate_pct >= 90.0), tooltip="Delivered on or before estimated date"),
        unsafe_allow_html=True
    )
with col2:
    st.markdown(
        render_kpi_card("Late Delivery Rate", format_percent(delivery_intel.late_rate_pct), delta=f"{delivery_intel.late_rate_pct:.1f}%", delta_is_positive=(delivery_intel.late_rate_pct <= 8.0), tooltip="Delivered past promised carrier date"),
        unsafe_allow_html=True
    )
with col3:
    st.markdown(
        render_kpi_card("Avg Actual Delivery Speed", f"{delivery_intel.avg_delivery_days:.1f} Days", tooltip="Elapsed days from purchase to customer delivery"),
        unsafe_allow_html=True
    )
with col4:
    st.markdown(
        render_kpi_card("Delivery Buffer Variance", f"{delivery_intel.avg_variance_days:+.1f} Days", tooltip="Estimated delivery days minus actual delivery days"),
        unsafe_allow_html=True
    )

st.markdown("---")

# 3. Fulfillment Status Funnel & Breakdown
col_funnel, col_status = st.columns(2)

with col_funnel:
    st.subheader("Order Fulfillment Lifecycle Funnel")
    if not delivery_intel.status_breakdown.empty:
        fig_status = px.bar(
            delivery_intel.status_breakdown,
            x="count",
            y="status",
            orientation="h",
            color="status",
            labels={"count": "Orders", "status": "Fulfillment Status"},
            color_discrete_sequence=["#2563EB", "#14B8A6", "#6366F1", "#F59E0B", "#EF4444"]
        )
        apply_plotly_theme(fig_status)
        fig_status.update_layout(showlegend=False, yaxis_title="", height=360)
        st.plotly_chart(fig_status, use_container_width=True)
    else:
        st.info("Status records unavailable.")

with col_status:
    st.subheader("Fulfillment Integrity Summary")
    summary_html = f"""
    <div style="background: #FFFFFF; border: 1px solid #EAECF0; border-radius: 10px; padding: 18px 22px; font-size: 13px; line-height: 1.7; margin-bottom: 12px; box-shadow: 0 1px 3px 0 rgba(16, 24, 40, 0.05); height: 280px; box-sizing: border-box;">
        <p style="margin: 4px 0;"><strong style="color: #2563EB;">• Total Recorded Orders:</strong> <span style="color: #101828; font-weight: 700;">{delivery_intel.total_orders:,}</span></p>
        <p style="margin: 4px 0;"><strong style="color: #2563EB;">• Successfully Delivered:</strong> <span style="color: #101828; font-weight: 700;">{delivery_intel.delivered_orders:,}</span> ({format_percent(delivery_intel.delivered_orders / max(delivery_intel.total_orders, 1) * 100)})</p>
        <p style="margin: 4px 0;"><strong style="color: #2563EB;">• In-Transit / Shipped:</strong> <span style="color: #101828; font-weight: 700;">{delivery_intel.shipped_orders:,}</span></p>
        <p style="margin: 4px 0;"><strong style="color: #2563EB;">• Canceled Orders:</strong> <span style="color: #101828; font-weight: 700;">{delivery_intel.canceled_orders:,}</span> ({format_percent(delivery_intel.canceled_orders / max(delivery_intel.total_orders, 1) * 100)})</p>
        <p style="margin: 4px 0;"><strong style="color: #2563EB;">• Unavailable (Stockout):</strong> <span style="color: #101828; font-weight: 700;">{delivery_intel.unavailable_orders:,}</span></p>
    </div>
    """
    st.markdown(clean_html(summary_html), unsafe_allow_html=True)
    if delivery_intel.late_rate_pct > 10.0:
        st.error(f"⚠️ High late-delivery rate: {delivery_intel.late_rate_pct:.1f}% exceeds target threshold (8.0%). Investigate carrier SLAs.")
    else:
        st.success(f"✅ On-time fulfillment within healthy bounds: {delivery_intel.on_time_rate_pct:.1f}% on-time deliveries.")

st.markdown("---")

# 4. Delivery Speed & Delay by Brazilian State
st.subheader("🗺️ Regional Logistics Performance by State")
if not delivery_intel.state_delivery_performance.empty:
    fig_state = px.bar(
        delivery_intel.state_delivery_performance.head(12),
        x="customer_state",
        y="avg_delivery_days",
        color="late_delivery_rate_pct",
        title="Average Delivery Days & Late Rate (%) by Customer State (Top 12 States)",
        labels={
            "customer_state": "State",
            "avg_delivery_days": "Avg Delivery Days",
            "late_delivery_rate_pct": "Late Rate (%)"
        },
        color_continuous_scale="Reds"
    )
    apply_plotly_theme(fig_state)
    fig_state.update_layout(height=380)
    st.plotly_chart(fig_state, use_container_width=True)

    with st.expander("View Full State SLA Adherence Data Table"):
        st.dataframe(
            delivery_intel.state_delivery_performance.rename(columns={
                "customer_state": "State",
                "orders": "Delivered Orders",
                "avg_delivery_days": "Avg Actual Days",
                "avg_estimated_days": "Avg Estimated Days",
                "late_orders": "Late Orders",
                "late_delivery_rate_pct": "Late Rate (%)",
                "avg_rating": "Avg Rating"
            }),
            use_container_width=True
        )
        st.download_button(
            label="⬇️ Export State Delivery Performance (CSV)",
            data=delivery_intel.state_delivery_performance.to_csv(index=False).encode("utf-8"),
            file_name="state_delivery_sla_performance.csv",
            mime="text/csv",
            use_container_width=True
        )
else:
    st.info("State delivery performance not available.")

st.markdown("---")

# 5. Impact Analysis: Delivery Delays vs Customer Review Scores
st.subheader("⭐ Customer Rating Impact: Delivery Delay Correlation")
st.markdown(
    """
    **Methodology & Integrity Disclosure:**
    *Do not claim causation from correlation.* While delayed deliveries strongly correlate with lower customer review scores, other confounding variables (e.g., product defects, misleading catalog photos, damaged packaging) also influence 1-star ratings.
    """
)

if not delivery_intel.review_delay_correlation.empty:
    corr_col1, corr_col2 = st.columns(2)

    with corr_col1:
        fig_rating_drop = px.bar(
            delivery_intel.review_delay_correlation,
            x="delay_bin",
            y="avg_review_score",
            color="avg_review_score",
            title="Average Review Score by Delivery Timeliness Tier",
            labels={"delay_bin": "Delivery Timeliness Tier", "avg_review_score": "Avg Rating (1-5)"},
            color_continuous_scale="RdYlGn"
        )
        apply_plotly_theme(fig_rating_drop)
        fig_rating_drop.update_layout(
            yaxis_range=[1, 5],
            coloraxis_showscale=False,
            height=420,
            margin=dict(l=58, r=18, t=76, b=105),
            title=dict(
                text="Average Review Score by Delivery Timeline",
                x=0.02, xanchor="left", y=0.98, yanchor="top",
                font=dict(size=14, color="#101828")
            ),
            xaxis=dict(tickangle=-25, automargin=True, tickfont=dict(size=9))
        )
        st.plotly_chart(fig_rating_drop, use_container_width=True)

    with corr_col2:
        fig_star_pct = px.bar(
            delivery_intel.review_delay_correlation,
            x="delay_bin",
            y=["pct_5_star", "pct_1_star"],
            barmode="group",
            title="5-Star vs 1-Star Review Share Across Delay Tiers",
            labels={"value": "Percentage of Reviews (%)", "delay_bin": "Delivery Timeliness Tier"},
            color_discrete_map={"pct_5_star": "#14B8A6", "pct_1_star": "#EF4444"}
        )
        apply_plotly_theme(fig_star_pct)
        fig_star_pct.update_layout(
            height=420,
            margin=dict(l=58, r=18, t=92, b=112),
            title=dict(
                text="5-Star vs 1-Star Review Share Across Delay Tiers",
                x=0.02, xanchor="left", y=0.98, yanchor="top",
                font=dict(size=13, color="#101828")
            ),
            xaxis=dict(tickangle=-25, automargin=True, tickfont=dict(size=9)),
            legend=dict(
                orientation="h",
                yanchor="top",
                y=-0.30,
                xanchor="center",
                x=0.5,
                font=dict(size=9)
            )
        )
        st.plotly_chart(fig_star_pct, use_container_width=True)
else:
    st.info("Delivery delay and review score correlation data not available.")

# 6. Technical SQL Showcase Expander
with st.expander("💻 View SQL Query: Delivery SLA Tiering & Satisfaction Ratings"):
    st.code(
        """
WITH delivery_tiers AS (
    SELECT 
        o.order_id,
        r.review_score,
        DATEDIFF(o.order_delivered_customer_date, o.order_estimated_delivery_date) AS delay_days,
        CASE 
            WHEN DATEDIFF(o.order_delivered_customer_date, o.order_estimated_delivery_date) <= -5 THEN '1. Over 5 Days Early'
            WHEN DATEDIFF(o.order_delivered_customer_date, o.order_estimated_delivery_date) <= 0 THEN '2. On Time (0-4 Days Early)'
            WHEN DATEDIFF(o.order_delivered_customer_date, o.order_estimated_delivery_date) BETWEEN 1 AND 3 THEN '3. 1-3 Days Late'
            WHEN DATEDIFF(o.order_delivered_customer_date, o.order_estimated_delivery_date) BETWEEN 4 AND 7 THEN '4. 4-7 Days Late'
            ELSE '5. Over 7 Days Late'
        END AS sla_tier
    FROM orders o
    INNER JOIN order_reviews r ON o.order_id = r.order_id
    WHERE o.order_status = 'delivered'
      AND o.order_delivered_customer_date IS NOT NULL
)
SELECT 
    sla_tier,
    COUNT(order_id) AS total_orders,
    ROUND(AVG(review_score), 2) AS avg_review_score,
    ROUND(SUM(CASE WHEN review_score = 5 THEN 1 ELSE 0 END) * 100.0 / COUNT(order_id), 1) AS pct_5_star,
    ROUND(SUM(CASE WHEN review_score = 1 THEN 1 ELSE 0 END) * 100.0 / COUNT(order_id), 1) AS pct_1_star
FROM delivery_tiers
GROUP BY sla_tier
ORDER BY sla_tier ASC;
        """,
        language="sql"
    )
    st.caption("Demonstrates CASE WHEN conditional tiering on date differences (DATEDIFF) and conditional aggregation to expose customer satisfaction degradation.")
