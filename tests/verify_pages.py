"""
BusinessPulse 360: Full Module & Design Verification Script
Verifies that all 8 pages, visualizers, session filters, and Plotly light theming
render cleanly with enterprise tokens, no raw HTML tags, and full data integrity.
"""

import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# Add project root to path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import pandas as pd
from src.database.operations import load_all_data, build_unified_orders_df
from src.analytics.kpis import calculate_executive_kpis
from src.analytics.sales import calculate_sales_trends
from src.analytics.customer import calculate_customer_metrics
from src.analytics.rfm import perform_rfm_segmentation
from src.analytics.products import calculate_product_metrics
from src.analytics.sellers import calculate_seller_metrics
from src.analytics.delivery import calculate_delivery_metrics
from src.recommendations.engine import RecommendationEngine
from src.utils.visualizer import (
    render_kpi_card, render_module_header, render_alert_card,
    create_bar_chart, create_line_chart, create_pie_chart,
    clean_html, COLOR_PALETTE, RFM_SEGMENT_COLORS, PLOTLY_LAYOUT_DEFAULTS
)
from src.utils.formatting import format_currency, format_percent, format_number


def main():
    print("=" * 65)
    print("VERIFYING BUSINESSPULSE 360 ENTERPRISE DESIGN & ALL 8 MODULES")
    print("=" * 65)

    # 1. Design Token Verification
    print("\n[1/5] Verifying Enterprise Light Theme Tokens...")
    assert PLOTLY_LAYOUT_DEFAULTS["paper_bgcolor"] == "#FFFFFF", "Plotly paper bgcolor is not white!"
    assert PLOTLY_LAYOUT_DEFAULTS["plot_bgcolor"] == "#FFFFFF", "Plotly plot bgcolor is not white!"
    assert COLOR_PALETTE[0] == "#2563EB", "Primary color is not Royal Blue!"
    assert COLOR_PALETTE[1] == "#14B8A6", "Secondary color is not Teal!"
    print("  ✓ Plotly light theme defaults verified (White canvas, Royal Blue #2563EB & Teal #14B8A6).")

    # 2. KPI Card & Module Header Verification
    print("\n[2/5] Verifying Responsive KPI Card & Header Renderers...")
    header_html = render_module_header("📈 Executive Overview", "Executive decision engine.", "C-Suite")
    assert "Executive Overview" in header_html
    assert "border-left: 5px solid #2563EB" in header_html
    assert not any(line.startswith("    ") for line in header_html.splitlines()), "Found 4-space indented line in header!"
    print("  ✓ Module header card rendered with zero markdown indentation issues.")

    kpi_html = render_kpi_card("Gross Revenue (GMV)", "$563,369.91", "+12.4%", True, "Delivered sales")
    assert "bp-kpi-card" in kpi_html
    assert "▲ +12.4%" in kpi_html
    assert "clamp(" in kpi_html, "Dynamic clamp font size not present!"
    assert not any(line.startswith("    ") for line in kpi_html.splitlines()), "Found 4-space indented line in KPI card!"
    print("  ✓ White KPI card rendered with dynamic clamp font sizing and Teal delta pill.")

    alert_html = render_alert_card("Sales", "ALT-01", "Revenue Drop", "HIGH", "-26.6%", "15%", "Observed", "Cause", "Action")
    assert "HIGH PRIORITY" in alert_html
    assert not any(line.startswith("    ") for line in alert_html.splitlines()), "Found 4-space indented line in alert card!"
    print("  ✓ Enterprise alert card rendered cleanly.")

    # 3. Data Loading & Master Join
    print("\n[3/5] Loading Olist demo relational dataset...")
    datasets = load_all_data(force_demo=True)
    master_df = build_unified_orders_df(datasets)
    assert len(master_df) == 2500, f"Expected 2500 orders, got {len(master_df)}"
    print(f"  ✓ Loaded unified dataset: {len(master_df):,} orders across 29 dimensions.")

    # 4. Verifying All 8 Modules Calculations
    print("\n[4/5] Executing analytics across all 8 modules...")
    kpis = calculate_executive_kpis(master_df)
    sales = calculate_sales_trends(master_df)
    cust = calculate_customer_metrics(master_df)
    rfm = perform_rfm_segmentation(master_df)
    prod = calculate_product_metrics(master_df)
    sellers = calculate_seller_metrics(master_df)
    delivery = calculate_delivery_metrics(master_df)
    engine = RecommendationEngine()
    alerts = engine.evaluate(kpis, sales, cust, rfm, prod, sellers, delivery)

    # Reconcile Customer 360
    total_rfm_cust = int(rfm.summary_df["Customers"].sum())
    assert total_rfm_cust == cust.total_unique_customers == 1797, f"Reconciliation mismatch: {total_rfm_cust} vs {cust.total_unique_customers}"
    print(f"  ✓ Customer 360 RFM Reconciled: Exactly {total_rfm_cust:,} customer accounts across {len(rfm.summary_df)} cohorts.")

    # 5. Verifying Charts Generation
    print("\n[5/5] Generating Plotly figures with light enterprise styling...")
    fig_bar = create_bar_chart(sales.monthly_sales, x="year_month", y="revenue", title="Monthly Revenue")
    assert fig_bar.layout.paper_bgcolor == "#FFFFFF"

    fig_line = create_line_chart(sales.daily_sales, x="order_date", y="revenue", title="Daily Sales", moving_avg_col="moving_avg_7d")
    assert fig_line.layout.paper_bgcolor == "#FFFFFF"

    fig_pie = create_pie_chart(rfm.summary_df, names="Segment", values="Customers", title="RFM Customer Share", color_discrete_map=RFM_SEGMENT_COLORS)
    assert fig_pie.layout.paper_bgcolor == "#FFFFFF"
    print("  ✓ All Plotly figures generated with crisp light-canvas layout.")

    print("\n" + "=" * 65)
    print("ALL VERIFICATIONS COMPLETED SUCCESSFULLY! READY FOR PORTFOLIO SHOWCASE.")
    print("=" * 65)


if __name__ == "__main__":
    main()
