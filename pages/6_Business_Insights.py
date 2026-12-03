"""
BusinessPulse 360: Module 6 - Business Insights & Recommendation Engine
Automated rule-based diagnostic engine inspecting live calculated business metrics
to output structured alerts, observed facts, root cause hypotheses, and actionable playbooks.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
from src.utils.session import init_session_state, render_sidebar_filters
from src.analytics.kpis import calculate_executive_kpis
from src.analytics.sales import calculate_sales_trends
from src.analytics.customer import calculate_customer_metrics
from src.analytics.rfm import perform_rfm_segmentation
from src.analytics.products import calculate_product_metrics
from src.analytics.sellers import calculate_seller_metrics
from src.analytics.delivery import calculate_delivery_metrics
from src.recommendations.engine import RecommendationEngine
from src.recommendations.rules import AlertSeverity, AlertCategory
from src.utils.visualizer import apply_plotly_theme, render_kpi_card, render_module_header, render_alert_card, clean_html

st.set_page_config(page_title="Business Insights & Recommendations | BusinessPulse 360", page_icon="💡", layout="wide")

init_session_state()
filtered_df, filters_applied = render_sidebar_filters()

# 1. Unified Enterprise Module Header
st.markdown(
    render_module_header(
        "💡 Strategic Business Insights & Recommendation Engine",
        "Automated algorithmic inspection of active business indicators against configurable enterprise thresholds.",
        "Decision Engine"
    ),
    unsafe_allow_html=True
)

# Empty state safeguard
if filtered_df is None or filtered_df.empty:
    st.warning("⚠️ No records match the active global filter selection. Please broaden your date range, state, or category filters in the sidebar.")
    st.stop()

# 2. Configurable Business Threshold Sliders in Expander
with st.expander("⚙️ Configure Strategic Alert Thresholds", expanded=False):
    st.markdown("Adjust enterprise sensitivity thresholds to test rule-based evaluation:")
    th_col1, th_col2, th_col3 = st.columns(3)
    with th_col1:
        th_rev = st.slider("Revenue Decline Alert Threshold (%)", min_value=5.0, max_value=40.0, value=15.0, step=1.0)
        th_rep = st.slider("Minimum Repeat Customer Rate (%)", min_value=1.0, max_value=25.0, value=5.0, step=0.5)
    with th_col2:
        th_late = st.slider("Maximum Late Delivery Rate (%)", min_value=2.0, max_value=20.0, value=8.0, step=0.5)
        th_star = st.slider("Minimum Acceptable Category Review Score", min_value=3.0, max_value=4.5, value=3.8, step=0.1)
    with th_col3:
        th_conc = st.slider("Top 3 Categories Concentration Cap (%)", min_value=20.0, max_value=70.0, value=40.0, step=5.0)
        th_freight = st.slider("Maximum Freight-to-Merchandise Ratio (%)", min_value=10.0, max_value=40.0, value=25.0, step=1.0)

# 3. Run Complete Analytics Engine
kpis = calculate_executive_kpis(filtered_df)
sales_intel = calculate_sales_trends(filtered_df)
cust_overview = calculate_customer_metrics(filtered_df)
rfm_result = perform_rfm_segmentation(filtered_df)
prod_intel = calculate_product_metrics(filtered_df)
seller_intel = calculate_seller_metrics(filtered_df)
delivery_intel = calculate_delivery_metrics(filtered_df)

# 4. Evaluate Rule Engine
engine = RecommendationEngine(thresholds={
    "revenue_decline_pct": th_rev,
    "min_repeat_rate_pct": th_rep,
    "max_late_delivery_pct": th_late,
    "min_review_score": th_star,
    "category_concentration_pct": th_conc,
    "max_freight_ratio_pct": th_freight
})

alerts = engine.evaluate(
    kpis=kpis,
    sales_intel=sales_intel,
    customer_overview=cust_overview,
    rfm_result=rfm_result,
    product_intel=prod_intel,
    seller_intel=seller_intel,
    delivery_intel=delivery_intel
)

# 5. Summary Badges
high_count = sum(1 for a in alerts if a.severity == AlertSeverity.HIGH)
med_count = sum(1 for a in alerts if a.severity == AlertSeverity.MEDIUM)
low_count = sum(1 for a in alerts if a.severity == AlertSeverity.LOW)

c1, c2, c3, c4 = st.columns(4)
with c1:
    st.markdown(render_kpi_card("Active Business Alerts", str(len(alerts)), tooltip="Total triggered diagnostic alerts"), unsafe_allow_html=True)
with c2:
    st.markdown(render_kpi_card("High Priority Risks", str(high_count), delta=f"{high_count} Critical" if high_count > 0 else "0", delta_is_positive=(high_count == 0), tooltip="Immediate business threats"), unsafe_allow_html=True)
with c3:
    st.markdown(render_kpi_card("Medium Priority Alerts", str(med_count), tooltip="Emerging operational variances"), unsafe_allow_html=True)
with c4:
    st.markdown(render_kpi_card("Low / Watchlist Alerts", str(low_count), tooltip="Proactive optimizations"), unsafe_allow_html=True)

st.markdown("---")

# 6. Filter Alerts by Severity / Category
filter_col1, filter_col2, filter_col3 = st.columns([2, 2, 1])
with filter_col1:
    selected_sev = st.multiselect("Filter by Severity:", ["HIGH", "MEDIUM", "LOW"], default=["HIGH", "MEDIUM", "LOW"])
with filter_col2:
    all_cats = list(set([a.category.value for a in alerts])) if alerts else []
    selected_cats = st.multiselect("Filter by Functional Domain:", all_cats, default=all_cats)
with filter_col3:
    st.write("")
    st.write("")
    if alerts:
        alerts_df = pd.DataFrame([{
            "Alert ID": a.id,
            "Title": a.title,
            "Severity": a.severity.value,
            "Domain": a.category.value,
            "Observed Metric": a.observed_metric,
            "Threshold": a.threshold,
            "Observed Fact": a.observed_fact,
            "Root Cause": a.possible_explanation,
            "Recommended Action": a.recommended_action
        } for a in alerts])
        st.download_button(
            label="⬇️ Export Alerts (CSV)",
            data=alerts_df.to_csv(index=False).encode("utf-8"),
            file_name="strategic_business_alerts.csv",
            mime="text/csv",
            use_container_width=True
        )

filtered_alerts = [
    a for a in alerts
    if a.severity.value in selected_sev and (not selected_cats or a.category.value in selected_cats)
]

# 7. Render Evidence-Based Alert Cards
st.subheader("📋 Active Evidence-Based Business Recommendations")
st.caption("Distinguishing Observed Fact (verifiable metric), Possible Explanation (hypothesis), and Recommended Action (playbook).")

if not filtered_alerts:
    st.success("🎉 No active business alerts match the selected criteria and thresholds.")
else:
    for a in filtered_alerts:
        alert_html = render_alert_card(
            category=a.category.value,
            alert_id=a.id,
            title=a.title,
            severity=a.severity.value,
            observed_metric=a.observed_metric,
            threshold=a.threshold,
            observed_fact=a.observed_fact,
            root_cause=a.possible_explanation,
            action=a.recommended_action
        )
        st.markdown(alert_html, unsafe_allow_html=True)

# 8. Methodological Disclaimer
st.markdown("---")
st.info(
    "🛡️ **Decision Support System Disclosure:** Displaying a recommendation does not imply the problem is resolved. Recommendations are diagnostic hypotheses backed by calculated variance from target thresholds."
)
