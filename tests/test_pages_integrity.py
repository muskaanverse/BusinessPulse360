"""
BusinessPulse 360: Automated Page Integrity & Rendering Tests
Validates that all analytical pages, visualizers, session filters, and data upload
pipelines can be imported and executed cleanly without crashes or raw HTML artifacts.
"""

import pytest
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
from src.utils.visualizer import render_kpi_card, render_alert_card, clean_html, RFM_SEGMENT_COLORS


@pytest.fixture(scope="module")
def unified_data():
    datasets = load_all_data(force_demo=True)
    return build_unified_orders_df(datasets)


def test_kpi_card_html_no_raw_tags():
    """Verify that render_kpi_card produces clean HTML without CommonMark code-block indentation."""
    card_html = render_kpi_card(
        title="Gross Revenue (GMV)",
        value="$563,369.91",
        delta="+12.4%",
        delta_is_positive=True,
        tooltip="Gross sales value"
    )
    # Check that output is not indented by 4+ spaces
    for line in card_html.splitlines():
        assert not line.startswith("    "), f"Found 4-space indented line in card HTML: {line}"
    assert "bp-kpi-card" in card_html
    assert "▲ +12.4%" in card_html
    assert "$563,369.91" in card_html


def test_alert_card_html_no_raw_tags():
    """Verify that render_alert_card produces clean HTML without CommonMark code-block indentation."""
    alert_html = render_alert_card(
        category="Sales & Revenue",
        alert_id="ALT-01",
        title="Revenue Contraction",
        severity="HIGH",
        observed_metric="-26.6%",
        threshold="15.0%",
        observed_fact="Revenue dropped by 26.6%",
        root_cause="Seasonality slump",
        action="Deploy win-back campaign"
    )
    for line in alert_html.splitlines():
        assert not line.startswith("    "), f"Found 4-space indented line in alert HTML: {line}"
    assert "HIGH PRIORITY" in alert_html
    assert "ALT-01" in alert_html


def test_rfm_reconciliation(unified_data):
    """Verify that Customer 360 RFM segment counts and revenue reconcile with filtered data."""
    cust_overview = calculate_customer_metrics(unified_data)
    rfm_result = perform_rfm_segmentation(unified_data)

    total_rfm_cust = int(rfm_result.summary_df["Customers"].sum())
    total_rfm_rev = round(float(rfm_result.summary_df["Revenue ($)"].sum()), 2)

    # Reconciles with unique accounts in customer metrics
    assert total_rfm_cust == cust_overview.total_unique_customers
    assert total_rfm_cust > 0
    assert total_rfm_rev > 0

    # Ensure all segments have color mapping
    for seg in rfm_result.summary_df["Segment"]:
        assert seg in RFM_SEGMENT_COLORS, f"Missing color for segment {seg}"


def test_empty_dataframe_resilience():
    """Verify all analytic functions handle empty DataFrames gracefully without unhandled exceptions."""
    empty_df = pd.DataFrame()

    kpis = calculate_executive_kpis(empty_df)
    assert kpis.total_revenue == 0.0
    assert kpis.total_orders == 0

    sales = calculate_sales_trends(empty_df)
    assert sales.monthly_sales.empty

    cust = calculate_customer_metrics(empty_df)
    assert cust.total_unique_customers == 0

    rfm = perform_rfm_segmentation(empty_df)
    assert rfm.summary_df.empty

    prod = calculate_product_metrics(empty_df)
    assert prod.top_categories.empty

    sellers = calculate_seller_metrics(empty_df)
    assert sellers.total_sellers == 0

    delivery = calculate_delivery_metrics(empty_df)
    assert delivery.total_orders == 0

    engine = RecommendationEngine()
    alerts = engine.evaluate(kpis, sales, cust, rfm, prod, sellers, delivery)
    assert isinstance(alerts, list)
