"""
BusinessPulse 360: Module 8 - Business Report Generator
Export active business analytics into CSV extracts, multi-tab Excel workbooks,
and print-ready executive HTML/PDF briefs.
"""

from datetime import datetime
import streamlit as st
import pandas as pd
from src.utils.session import init_session_state, render_sidebar_filters
from src.analytics.kpis import calculate_executive_kpis
from src.analytics.sales import calculate_sales_trends
from src.analytics.customer import calculate_customer_metrics
from src.analytics.rfm import perform_rfm_segmentation
from src.analytics.products import calculate_product_metrics
from src.analytics.sellers import calculate_seller_metrics
from src.analytics.delivery import calculate_delivery_metrics
from src.recommendations.engine import RecommendationEngine
from src.reports.generator import ReportGenerator
from src.utils.visualizer import render_kpi_card, render_module_header, clean_html
from src.utils.formatting import format_currency, format_number

st.set_page_config(page_title="Report Generator | BusinessPulse 360", page_icon="📄", layout="wide")

init_session_state()
filtered_df, filters_applied = render_sidebar_filters()

# 1. Unified Enterprise Module Header
st.markdown(
    render_module_header(
        "📄 Executive Business Report Generator",
        "Compile active calculated metrics, RFM cohorts, logistics SLAs, and strategic alerts into multi-format executive deliverables.",
        "Report Center"
    ),
    unsafe_allow_html=True
)

# Empty state safeguard
if filtered_df is None or filtered_df.empty:
    st.warning("⚠️ No records match the active global filter selection. Please broaden your date range, state, or category filters in the sidebar.")
    st.stop()

# Compute all metrics on current filtered scope
kpis = calculate_executive_kpis(filtered_df)
sales_intel = calculate_sales_trends(filtered_df)
cust_overview = calculate_customer_metrics(filtered_df)
rfm_result = perform_rfm_segmentation(filtered_df)
prod_intel = calculate_product_metrics(filtered_df)
seller_intel = calculate_seller_metrics(filtered_df)
delivery_intel = calculate_delivery_metrics(filtered_df)

engine = RecommendationEngine()
alerts = engine.evaluate(
    kpis=kpis,
    sales_intel=sales_intel,
    customer_overview=cust_overview,
    rfm_result=rfm_result,
    product_intel=prod_intel,
    seller_intel=seller_intel,
    delivery_intel=delivery_intel
)

# 2. Scope Metadata Banner (White Card)
scope_html = f"""
<div style="background: #FFFFFF; border: 1px solid #EAECF0; border-left: 4px solid #2563EB; border-radius: 10px; padding: 14px 20px; margin-bottom: 22px; box-shadow: 0 1px 3px 0 rgba(16, 24, 40, 0.06);">
    <strong style="color: #2563EB;">Active Report Scope:</strong>
    <span style="color: #475467; margin-left: 10px;">Orders: <strong style="color: #101828;">{format_number(kpis.total_orders)}</strong> | Revenue: <strong style="color: #101828;">{format_currency(kpis.total_revenue)}</strong> | Active Alerts: <strong style="color: #101828;">{len(alerts)}</strong></span>
</div>
"""
st.markdown(clean_html(scope_html), unsafe_allow_html=True)

# 3. Export Format Selection Cards
st.subheader("Select Desired Export Format")

exp_col1, exp_col2, exp_col3 = st.columns(3)

# 1. Multi-tab Excel (.xlsx)
with exp_col1:
    excel_card_html = """
    <div style="background: #FFFFFF; border: 1px solid #EAECF0; border-radius: 10px; padding: 18px; min-height: 130px; margin-bottom: 12px; box-shadow: 0 1px 3px 0 rgba(16, 24, 40, 0.05);">
        <div style="font-size: 16px; font-weight: bold; color: #10B981; margin-bottom: 6px;">📊 Comprehensive Excel (.xlsx)</div>
        <p style="font-size: 12.5px; color: #475467; line-height: 1.45; margin: 0;">
            Multi-tab formatted spreadsheet containing Executive KPIs, Monthly Sales Trends, RFM Customer Breakdown, Category Pareto, and Strategic Recommendations.
        </p>
    </div>
    """
    st.markdown(clean_html(excel_card_html), unsafe_allow_html=True)
    with st.spinner("Compiling Excel workbook..."):
        excel_bytes = ReportGenerator.generate_excel_workbook(
            kpis=kpis,
            sales_intel=sales_intel,
            rfm_result=rfm_result,
            product_intel=prod_intel,
            delivery_intel=delivery_intel,
            alerts=alerts
        )
    st.download_button(
        label="⬇️ Download Excel Report (.xlsx)",
        data=excel_bytes,
        file_name=f"BusinessPulse360_Report_{datetime.now().strftime('%Y%m%d')}.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        use_container_width=True
    )

# 2. Executive HTML / Print to PDF Brief
with exp_col2:
    brief_card_html = """
    <div style="background: #FFFFFF; border: 1px solid #EAECF0; border-radius: 10px; padding: 18px; min-height: 130px; margin-bottom: 12px; box-shadow: 0 1px 3px 0 rgba(16, 24, 40, 0.05);">
        <div style="font-size: 16px; font-weight: bold; color: #2563EB; margin-bottom: 6px;">📑 Executive PDF / HTML Brief</div>
        <p style="font-size: 12.5px; color: #475467; line-height: 1.45; margin: 0;">
            Self-contained, presentation-ready briefing document. Formatted for executive review, boardroom presentations, or printing directly to PDF (Ctrl+P).
        </p>
    </div>
    """
    st.markdown(clean_html(brief_card_html), unsafe_allow_html=True)
    html_brief = ReportGenerator.generate_html_business_brief(
        kpis=kpis,
        sales_intel=sales_intel,
        rfm_result=rfm_result,
        delivery_intel=delivery_intel,
        alerts=alerts,
        filters_applied=filters_applied
    )
    st.download_button(
        label="⬇️ Download HTML Brief (.html)",
        data=html_brief.encode("utf-8"),
        file_name=f"BusinessPulse360_Brief_{datetime.now().strftime('%Y%m%d')}.html",
        mime="text/html",
        use_container_width=True
    )

# 3. Raw Filtered Data Extract (.csv)
with exp_col3:
    csv_card_html = """
    <div style="background: #FFFFFF; border: 1px solid #EAECF0; border-radius: 10px; padding: 18px; min-height: 130px; margin-bottom: 12px; box-shadow: 0 1px 3px 0 rgba(16, 24, 40, 0.05);">
        <div style="font-size: 16px; font-weight: bold; color: #F59E0B; margin-bottom: 6px;">📥 Raw Filtered Extract (.csv)</div>
        <p style="font-size: 12.5px; color: #475467; line-height: 1.45; margin: 0;">
            Direct transaction extract of active filtered records for external statistical modeling in Power BI, Tableau, or R.
        </p>
    </div>
    """
    st.markdown(clean_html(csv_card_html), unsafe_allow_html=True)
    csv_bytes = ReportGenerator.generate_csv_export(filtered_df)
    st.download_button(
        label="⬇️ Download Filtered CSV (.csv)",
        data=csv_bytes,
        file_name=f"BusinessPulse360_Data_{datetime.now().strftime('%Y%m%d')}.csv",
        mime="text/csv",
        use_container_width=True
    )

st.markdown("---")

# 4. Live Report Preview Section
st.subheader("👁️ Live Preview of Executive Briefing Document")
with st.expander("Click to Preview HTML Executive Briefing in Browser", expanded=True):
    st.components.v1.html(html_brief, height=650, scrolling=True)
