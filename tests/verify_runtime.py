"""
BusinessPulse 360: Full Runtime & Data Pipeline Verification Script
Executes all data loaders, master joins, analytics engines, recommendation rules,
and Excel/HTML/CSV exports to verify 100% runtime integrity.
"""

import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# Add project root to path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.database.operations import load_all_data, build_unified_orders_df
from src.analytics.kpis import calculate_executive_kpis
from src.analytics.sales import calculate_sales_trends
from src.analytics.customer import calculate_customer_metrics
from src.analytics.rfm import perform_rfm_segmentation
from src.analytics.products import calculate_product_metrics
from src.analytics.sellers import calculate_seller_metrics
from src.analytics.delivery import calculate_delivery_metrics
from src.recommendations.engine import RecommendationEngine
from src.reports.generator import ReportGenerator

def main():
    print("=" * 60)
    print("RUNNING BUSINESSPULSE 360 FULL RUNTIME VERIFICATION")
    print("=" * 60)

    # 1. Load Olist Demo Data
    print("\n[1/6] Loading Olist demo dataset tables...")
    datasets = load_all_data(force_demo=True)
    for table_name, df in datasets.items():
        print(f"  ✓ Loaded '{table_name}': {len(df):,} rows, {len(df.columns)} columns")
    assert len(datasets) == 8, f"Expected 8 tables, got {len(datasets)}"

    # 2. Build Unified Master Analytics DataFrame
    print("\n[2/6] Building unified master orders DataFrame...")
    master_df = build_unified_orders_df(datasets)
    print(f"  ✓ Unified master dataset: {len(master_df):,} orders, {len(master_df.columns)} columns")
    assert not master_df.empty, "Unified master DataFrame is empty!"
    assert "total_price" in master_df.columns, "Missing 'total_price' column in master DataFrame"
    assert "order_status" in master_df.columns, "Missing 'order_status' column in master DataFrame"

    # 3. Compute All Business Analytics & KPIs
    print("\n[3/6] Computing all 8 analytical modules...")
    kpis = calculate_executive_kpis(master_df)
    print(f"  ✓ Executive KPIs: Gross Revenue = ${kpis.total_revenue:,.2f}, Total Orders = {kpis.total_orders:,}, Unique Customers = {kpis.unique_customers:,}, AOV = ${kpis.average_order_value:.2f}, Repeat Rate = {kpis.repeat_customer_rate:.1f}%")

    sales_intel = calculate_sales_trends(master_df)
    print(f"  ✓ Sales Intelligence: {len(sales_intel.monthly_sales)} monthly periods, {len(sales_intel.daily_sales)} daily data points, {len(sales_intel.decline_periods)} detected slump periods")

    cust_overview = calculate_customer_metrics(master_df)
    print(f"  ✓ Customer 360: {cust_overview.total_unique_customers:,} unique accounts, CLV = ${cust_overview.avg_customer_lifetime_value:.2f}")

    rfm_result = perform_rfm_segmentation(master_df)
    print(f"  ✓ RFM Segmentation: {len(rfm_result.summary_df)} behavioral cohorts identified (Reference date: {rfm_result.reference_date})")

    prod_intel = calculate_product_metrics(master_df)
    print(f"  ✓ Product Intelligence: Top {len(prod_intel.top_categories)} categories, {len(prod_intel.pareto_categories)} Pareto distribution categories")

    seller_intel = calculate_seller_metrics(master_df)
    print(f"  ✓ Seller Intelligence: {seller_intel.total_sellers} sellers analyzed, top 10 sellers GMV share = {seller_intel.top_sellers_share_pct:.1f}%")

    delivery_intel = calculate_delivery_metrics(master_df)
    print(f"  ✓ Delivery Operations: {delivery_intel.delivered_orders:,} delivered orders, On-Time Rate = {delivery_intel.on_time_rate_pct:.1f}%, Late Rate = {delivery_intel.late_rate_pct:.1f}%, Avg Days = {delivery_intel.avg_delivery_days:.1f}")

    # 4. Recommendation Engine
    print("\n[4/6] Evaluating rule-based recommendation engine...")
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
    print(f"  ✓ Generated {len(alerts)} evidence-based strategic alerts:")
    for a in alerts:
        print(f"    • [{a.severity.value}] {a.title} ({a.observed_metric})")

    # 5. Multi-Format Report Generator Verification
    print("\n[5/6] Verifying multi-format report exports (Excel, HTML, CSV)...")
    csv_bytes = ReportGenerator.generate_csv_export(master_df.head(100))
    print(f"  ✓ CSV export generated: {len(csv_bytes):,} bytes")
    assert len(csv_bytes) > 0, "CSV export failed!"

    excel_bytes = ReportGenerator.generate_excel_workbook(
        kpis=kpis,
        sales_intel=sales_intel,
        rfm_result=rfm_result,
        product_intel=prod_intel,
        delivery_intel=delivery_intel,
        alerts=alerts
    )
    print(f"  ✓ Multi-tab Excel workbook generated: {len(excel_bytes):,} bytes")
    assert len(excel_bytes) > 0, "Excel export failed!"

    html_brief = ReportGenerator.generate_html_business_brief(
        kpis=kpis,
        sales_intel=sales_intel,
        rfm_result=rfm_result,
        delivery_intel=delivery_intel,
        alerts=alerts,
        filters_applied={"Scope": "All Active Orders"}
    )
    print(f"  ✓ Executive HTML/PDF brief generated: {len(html_brief):,} characters")
    assert "<html" in html_brief, "HTML brief generation failed!"

    # 6. Verification Complete
    print("\n[6/6] All verification checks PASSED successfully with zero errors!")
    print("=" * 60)
    return True

if __name__ == "__main__":
    main()
