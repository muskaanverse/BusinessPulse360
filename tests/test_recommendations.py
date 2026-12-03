"""
Unit Tests: Rule-Based Recommendation Engine
"""

import pytest
import pandas as pd
from src.recommendations.engine import RecommendationEngine
from src.recommendations.rules import AlertSeverity, AlertCategory
from src.analytics.kpis import ExecutiveKPIs
from src.analytics.delivery import DeliveryIntelligence


def test_recommendation_engine_triggers():
    # 1. Simulate KPIs with sharp revenue drop and low repeat rate
    kpis = ExecutiveKPIs(
        total_revenue=50000.0,
        total_orders=500,
        unique_customers=480,
        average_order_value=100.0,
        repeat_customer_rate=2.5,   # Trigger: Below 5.0%
        average_review_score=4.2,
        delivered_order_rate=95.0,
        average_delivery_days=12.0,
        total_freight=18000.0,
        freight_ratio=36.0,         # Trigger: Above 25.0%
        revenue_growth_pct=-22.0    # Trigger: Drop > 15.0%
    )

    # 2. Simulate Delivery Intelligence with elevated late rate
    empty_df = pd.DataFrame()
    delivery_intel = DeliveryIntelligence(
        total_orders=500,
        delivered_orders=475,
        shipped_orders=15,
        canceled_orders=5,
        unavailable_orders=5,
        on_time_orders=400,
        late_orders=75,
        on_time_rate_pct=84.2,
        late_rate_pct=15.8,         # Trigger: Above 8.0%
        avg_delivery_days=14.0,
        avg_estimated_days=12.0,
        avg_variance_days=-2.0,
        status_breakdown=empty_df,
        state_delivery_performance=empty_df,
        review_delay_correlation=empty_df
    )

    engine = RecommendationEngine()
    alerts = engine.evaluate(
        kpis=kpis,
        sales_intel=None,
        customer_overview=None,
        rfm_result=None,
        product_intel=None,
        seller_intel=None,
        delivery_intel=delivery_intel
    )

    alert_ids = [a.id for a in alerts]

    # Check that Revenue Decline alert fired
    assert "ALERT_REV_001" in alert_ids
    # Check that Customer Retention alert fired
    assert "ALERT_RET_001" in alert_ids
    # Check that Late Delivery SLA alert fired
    assert "ALERT_OPS_001" in alert_ids
    # Check that Freight Friction alert fired
    assert "ALERT_OPS_002" in alert_ids

    # Verify structured fields
    rev_alert = next(a for a in alerts if a.id == "ALERT_REV_001")
    assert rev_alert.severity == AlertSeverity.MEDIUM or rev_alert.severity == AlertSeverity.HIGH
    assert len(rev_alert.observed_fact) > 0
    assert len(rev_alert.possible_explanation) > 0
    assert len(rev_alert.recommended_action) > 0
