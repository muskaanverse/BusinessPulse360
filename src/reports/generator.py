"""
BusinessPulse 360: Multi-Format Business Report Generator
Compiles active analytical datasets and calculated KPIs into
CSV exports, multi-tab Excel workbooks, and professional executive PDF/HTML briefs.
"""

import io
from datetime import datetime
from typing import Dict, Any, List, Optional
import pandas as pd


class ReportGenerator:
    """
    Produces audit-ready, presentation-grade exports and executive reports.
    """

    @staticmethod
    def generate_csv_export(df: pd.DataFrame) -> bytes:
        """Converts filtered DataFrame into downloadable CSV bytes."""
        buffer = io.StringIO()
        df.to_csv(buffer, index=False)
        return buffer.getvalue().encode("utf-8")

    @staticmethod
    def generate_excel_workbook(
        kpis: Any,
        sales_intel: Any,
        rfm_result: Any,
        product_intel: Any,
        delivery_intel: Any,
        alerts: List[Any]
    ) -> bytes:
        """
        Creates a multi-tab Excel workbook containing all calculated business analytics.
        """
        output = io.BytesIO()

        with pd.ExcelWriter(output, engine="openpyxl") as writer:
            # 1. Executive KPIs Sheet
            kpi_data = [
                {"KPI": "Total Gross Revenue ($)", "Value": kpis.total_revenue},
                {"KPI": "Total Orders Placed", "Value": kpis.total_orders},
                {"KPI": "Unique Active Customers", "Value": kpis.unique_customers},
                {"KPI": "Average Order Value ($)", "Value": kpis.average_order_value},
                {"KPI": "Repeat Customer Rate (%)", "Value": kpis.repeat_customer_rate},
                {"KPI": "Average Review Score (1-5)", "Value": kpis.average_review_score},
                {"KPI": "Delivered Order Rate (%)", "Value": kpis.delivered_order_rate},
                {"KPI": "Average Delivery Duration (Days)", "Value": kpis.average_delivery_days},
                {"KPI": "Total Freight Value ($)", "Value": kpis.total_freight},
                {"KPI": "Freight-to-Revenue Ratio (%)", "Value": kpis.freight_ratio},
                {"KPI": "MoM Revenue Growth (%)", "Value": kpis.revenue_growth_pct or "N/A"},
                {"KPI": "MoM Order Volume Growth (%)", "Value": kpis.orders_growth_pct or "N/A"}
            ]
            pd.DataFrame(kpi_data).to_excel(writer, sheet_name="Executive_KPIs", index=False)

            # 2. Monthly Sales Trends
            if sales_intel and not sales_intel.monthly_sales.empty:
                sales_intel.monthly_sales.to_excel(writer, sheet_name="Monthly_Sales", index=False)

            # 3. RFM Customer Segmentation
            if rfm_result and not rfm_result.summary_df.empty:
                rfm_result.summary_df.to_excel(writer, sheet_name="RFM_Segmentation", index=False)

            # 4. Product Categories & Pareto
            if product_intel and not product_intel.pareto_categories.empty:
                product_intel.pareto_categories.to_excel(writer, sheet_name="Category_Pareto", index=False)

            # 5. Delivery Performance by State
            if delivery_intel and not delivery_intel.state_delivery_performance.empty:
                delivery_intel.state_delivery_performance.to_excel(writer, sheet_name="Delivery_SLA_State", index=False)

            # 6. Strategic Business Alerts & Recommendations
            if alerts:
                alert_rows = [
                    {
                        "Alert ID": a.id,
                        "Title": a.title,
                        "Severity": a.severity.value,
                        "Category": a.category.value,
                        "Observed Metric": a.observed_metric,
                        "Threshold": a.threshold,
                        "Observed Fact": a.observed_fact,
                        "Possible Explanation": a.possible_explanation,
                        "Recommended Action": a.recommended_action
                    }
                    for a in alerts
                ]
                pd.DataFrame(alert_rows).to_excel(writer, sheet_name="Strategic_Recommendations", index=False)

        return output.getvalue()

    @staticmethod
    def generate_html_business_brief(
        kpis: Any,
        sales_intel: Any,
        rfm_result: Any,
        delivery_intel: Any,
        alerts: List[Any],
        filters_applied: Dict[str, Any]
    ) -> str:
        """
        Renders a self-contained, print-ready HTML executive summary document.
        Can be viewed directly in-browser or printed to PDF via browser print (Ctrl+P).
        """
        now_str = datetime.now().strftime("%B %d, %Y - %H:%M UTC")

        # Build Alert HTML Cards
        alert_cards_html = ""
        for a in alerts:
            sev_color = "#DC2626" if a.severity.value == "HIGH" else ("#F59E0B" if a.severity.value == "MEDIUM" else "#2563EB")
            alert_cards_html += f"""
            <div style="border-left: 4px solid {sev_color}; background: #F8FAFC; padding: 14px 18px; margin-bottom: 14px; border-radius: 4px;">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <strong style="color: #0F172A; font-size: 15px;">{a.title}</strong>
                    <span style="background: {sev_color}; color: white; padding: 2px 8px; border-radius: 12px; font-size: 11px; font-weight: bold;">{a.severity.value}</span>
                </div>
                <p style="margin: 6px 0; color: #475569; font-size: 13px;"><strong>Observed Fact:</strong> {a.observed_fact}</p>
                <p style="margin: 6px 0; color: #475569; font-size: 13px;"><strong>Possible Root Cause:</strong> {a.possible_explanation}</p>
                <div style="margin-top: 8px; padding-top: 8px; border-top: 1px dashed #CBD5E1; color: #0F766E; font-size: 13px;">
                    <strong>Recommended Business Action:</strong> {a.recommended_action}
                </div>
            </div>
            """

        if not alert_cards_html:
            alert_cards_html = "<p style='color: #64748B;'>No critical threshold violations detected in current dataset.</p>"

        # Build Filter metadata
        filter_items = "".join([f"<li><strong>{k}:</strong> {v}</li>" for k, v in filters_applied.items()])

        html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>BusinessPulse 360 - Executive Business Intelligence Brief</title>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
            color: #0F172A;
            line-height: 1.5;
            padding: 30px;
            max-width: 900px;
            margin: auto;
            background: #FFFFFF;
        }}
        .header {{
            border-bottom: 2px solid #0D9488;
            padding-bottom: 16px;
            margin-bottom: 24px;
            display: flex;
            justify-content: space-between;
            align-items: flex-end;
        }}
        .header h1 {{
            margin: 0;
            color: #0F172A;
            font-size: 26px;
        }}
        .header .tagline {{
            color: #0D9488;
            font-size: 14px;
            font-weight: 600;
        }}
        .meta {{
            color: #64748B;
            font-size: 12px;
            text-align: right;
        }}
        .kpi-grid {{
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 12px;
            margin-bottom: 24px;
        }}
        .kpi-card {{
            background: #F1F5F9;
            padding: 14px;
            border-radius: 6px;
            border: 1px solid #E2E8F0;
        }}
        .kpi-title {{
            font-size: 11px;
            color: #64748B;
            text-transform: uppercase;
            font-weight: 600;
        }}
        .kpi-value {{
            font-size: 22px;
            font-weight: bold;
            color: #0F172A;
            margin-top: 4px;
        }}
        .section-title {{
            font-size: 18px;
            color: #0F172A;
            border-bottom: 1px solid #E2E8F0;
            padding-bottom: 6px;
            margin-top: 28px;
            margin-bottom: 14px;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            font-size: 13px;
            margin-bottom: 18px;
        }}
        th, td {{
            padding: 8px 12px;
            border: 1px solid #E2E8F0;
            text-align: left;
        }}
        th {{
            background: #F8FAFC;
            color: #475569;
            font-weight: 600;
        }}
        .disclaimer {{
            background: #FFFBEB;
            border: 1px solid #FCD34D;
            color: #92400E;
            padding: 12px;
            border-radius: 4px;
            font-size: 12px;
            margin-top: 30px;
        }}
        @media print {{
            body {{ padding: 0; }}
            button {{ display: none; }}
        }}
    </style>
</head>
<body>
    <div class="header">
        <div>
            <h1>BusinessPulse 360</h1>
            <div class="tagline">Turn Business Data Into Better Decisions</div>
        </div>
        <div class="meta">
            <div><strong>Report Generated:</strong> {now_str}</div>
            <div><strong>System Mode:</strong> Verified Analytics Engine</div>
        </div>
    </div>

    <div style="background: #F8FAFC; padding: 12px 16px; border-radius: 6px; margin-bottom: 20px; font-size: 13px;">
        <strong>Active Scope & Filters:</strong>
        <ul style="margin: 4px 0 0 16px; padding: 0;">
            {filter_items}
        </ul>
    </div>

    <h2 class="section-title">1. Executive Performance Indicators</h2>
    <div class="kpi-grid">
        <div class="kpi-card">
            <div class="kpi-title">Gross Revenue (GMV)</div>
            <div class="kpi-value">${kpis.total_revenue:,.2f}</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-title">Delivered Orders</div>
            <div class="kpi-value">{kpis.total_orders:,}</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-title">Average Order Value</div>
            <div class="kpi-value">${kpis.average_order_value:.2f}</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-title">Repeat Customer Rate</div>
            <div class="kpi-value">{kpis.repeat_customer_rate:.1f}%</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-title">Average Review Score</div>
            <div class="kpi-value">{kpis.average_review_score:.2f} / 5</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-title">Delivered Order Rate</div>
            <div class="kpi-value">{kpis.delivered_order_rate:.1f}%</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-title">Avg Delivery Speed</div>
            <div class="kpi-value">{kpis.average_delivery_days:.1f} Days</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-title">Freight Ratio</div>
            <div class="kpi-value">{kpis.freight_ratio:.1f}%</div>
        </div>
    </div>

    <h2 class="section-title">2. Rule-Based Business Recommendations</h2>
    {alert_cards_html}

    <div class="disclaimer">
        <strong>Analytical Governance & Integrity Disclaimer:</strong>
        All figures presented herein reflect actual dynamic calculations performed on the active transaction records. Because product manufacturing cost (COGS) is not tracked in the public Olist marketplace dataset, metrics strictly denote Gross Revenue (GMV) and transaction volume. Recommendations represent evidence-based decision frameworks rather than guaranteed operational outcomes.
    </div>
</body>
</html>"""
        return html
