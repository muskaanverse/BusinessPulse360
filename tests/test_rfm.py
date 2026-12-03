"""
Unit Tests: RFM Segmentation Engine
"""

import pytest
import pandas as pd
from datetime import datetime, timedelta
from src.analytics.rfm import perform_rfm_segmentation


def test_rfm_segmentation_logic():
    base_date = datetime(2023, 6, 1)
    
    # Create 50 customers to allow quintile bins
    records = []
    for i in range(1, 51):
        # Vary recency and spend
        cust_id = f"CUST_{i:03d}"
        days_ago = i * 2  # CUST_001 is most recent (2 days), CUST_050 is oldest (100 days)
        spend = 50.0 + (51 - i) * 10  # CUST_001 spends the most, CUST_050 spends least
        order_count = 3 if i <= 10 else (2 if i <= 25 else 1)
        
        for ord_idx in range(1, order_count + 1):
            records.append({
                "order_id": f"ORD_{i}_{ord_idx}",
                "customer_unique_id": cust_id,
                "order_status": "delivered",
                "order_purchase_timestamp": base_date - timedelta(days=days_ago),
                "total_price": spend / order_count
            })

    df = pd.DataFrame(records)
    res = perform_rfm_segmentation(df)

    assert len(res.customer_rfm_df) == 50
    assert "segment" in res.customer_rfm_df.columns
    assert "r_score" in res.customer_rfm_df.columns
    assert "f_score" in res.customer_rfm_df.columns
    assert "m_score" in res.customer_rfm_df.columns
    assert not res.summary_df.empty

    # Verify Champions segment exists and contains high R and FM customers
    champions = res.customer_rfm_df[res.customer_rfm_df["segment"] == "Champions"]
    assert len(champions) > 0
    for _, row in champions.iterrows():
        assert row["r_score"] >= 4
        assert (row["f_score"] + row["m_score"]) >= 8


def test_rfm_empty():
    res = perform_rfm_segmentation(pd.DataFrame())
    assert res.customer_rfm_df.empty
    assert res.summary_df.empty
    assert len(res.segment_summary) == 0
