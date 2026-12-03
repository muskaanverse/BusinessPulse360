"""
Unit Tests: Executive KPI Calculation Engine
"""

import pytest
import pandas as pd
from datetime import datetime, timedelta
from src.analytics.kpis import calculate_executive_kpis


def test_kpi_calculation_basic():
    # Construct synthetic orders dataframe
    data = {
        "order_id": ["O1", "O2", "O3", "O4"],
        "customer_unique_id": ["C1", "C2", "C1", "C3"],
        "order_status": ["delivered", "delivered", "delivered", "canceled"],
        "total_price": [100.0, 200.0, 150.0, 300.0],
        "total_freight": [15.0, 25.0, 20.0, 30.0],
        "order_purchase_timestamp": [
            datetime(2023, 1, 1), datetime(2023, 1, 5), datetime(2023, 2, 1), datetime(2023, 2, 5)
        ],
        "review_score": [5.0, 4.0, 5.0, 1.0],
        "delivery_duration_days": [5.0, 8.0, 6.0, None]
    }
    df = pd.DataFrame(data)
    kpis = calculate_executive_kpis(df)

    # Delivered orders only for revenue: O1 (100) + O2 (200) + O3 (150) = 450.00
    assert kpis.total_revenue == 450.0
    assert kpis.total_orders == 4
    assert kpis.unique_customers == 3
    # AOV: 450 / 3 delivered orders = 150.00
    assert kpis.average_order_value == 150.0
    # Customer C1 placed 2 orders out of 3 customers -> 1/3 = 33.33%
    assert abs(kpis.repeat_customer_rate - 33.33) < 0.1
    # Delivered order rate: 3 / 4 = 75.0%
    assert kpis.delivered_order_rate == 75.0
    # Average delivery days: (5 + 8 + 6) / 3 = 6.3 days
    assert abs(kpis.average_delivery_days - 6.3) < 0.1


def test_kpi_empty_dataframe():
    empty_df = pd.DataFrame()
    kpis = calculate_executive_kpis(empty_df)
    assert kpis.total_revenue == 0.0
    assert kpis.total_orders == 0
    assert kpis.unique_customers == 0
    assert kpis.average_order_value == 0.0
    assert kpis.repeat_customer_rate == 0.0
