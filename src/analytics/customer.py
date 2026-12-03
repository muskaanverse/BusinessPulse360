"""
BusinessPulse 360: Customer 360 Overview
Computes customer base dimensions, purchase cadence, acquisition trends,
and geographic customer distribution.
"""

from dataclasses import dataclass
from typing import Dict, Any, Optional
import pandas as pd
import numpy as np


@dataclass
class CustomerOverview:
    total_unique_customers: int
    one_time_buyers: int
    repeat_buyers: int
    repeat_buyer_rate: float
    avg_customer_lifetime_value: float
    avg_orders_per_customer: float
    acquisition_trend: pd.DataFrame
    frequency_distribution: pd.DataFrame
    customer_state_distribution: pd.DataFrame


def calculate_customer_metrics(df: pd.DataFrame) -> CustomerOverview:
    """
    Evaluates customer behavioral patterns and retention health.
    """
    if df is None or df.empty:
        empty_df = pd.DataFrame()
        return CustomerOverview(0, 0, 0, 0.0, 0.0, 0.0, empty_df, empty_df, empty_df)

    cust_col = "customer_unique_id" if "customer_unique_id" in df.columns else "customer_id"
    price_col = "total_price" if "total_price" in df.columns else "total_order_value"
    date_col = "order_purchase_timestamp"

    delivered = df[df["order_status"] == "delivered"].copy()
    if delivered.empty:
        delivered = df.copy()

    delivered = delivered.dropna(subset=[date_col]).copy()
    delivered[date_col] = pd.to_datetime(delivered[date_col])

    # Customer lifetime aggregation
    cust_agg = delivered.groupby(cust_col).agg(
        total_orders=("order_id", "nunique"),
        total_spend=(price_col, "sum"),
        first_purchase=(date_col, "min"),
        last_purchase=(date_col, "max"),
        state=("customer_state", "first") if "customer_state" in delivered.columns else ("order_id", "count")
    ).reset_index()

    total_unique = len(cust_agg)
    one_time = int((cust_agg["total_orders"] == 1).sum())
    repeat = int((cust_agg["total_orders"] > 1).sum())
    repeat_rate = round((repeat / max(total_unique, 1)) * 100, 2)
    avg_clv = round(float(cust_agg["total_spend"].mean()), 2) if not cust_agg.empty else 0.0
    avg_orders = round(float(cust_agg["total_orders"].mean()), 2) if not cust_agg.empty else 0.0

    # 1. Customer Acquisition Trend (First purchase date by month)
    cust_agg["cohort_month"] = cust_agg["first_purchase"].dt.strftime("%Y-%m")
    acquisition = cust_agg.groupby("cohort_month").agg(
        new_customers=(cust_col, "count"),
        cohort_revenue=("total_spend", "sum")
    ).reset_index().sort_values("cohort_month")

    # 2. Purchase Frequency Distribution
    freq_bins = cust_agg["total_orders"].value_counts().reset_index()
    freq_bins.columns = ["orders_count", "customer_count"]
    freq_bins = freq_bins.sort_values("orders_count")
    freq_bins["percentage"] = ((freq_bins["customer_count"] / max(total_unique, 1)) * 100).round(2)

    # 3. State Distribution
    if "customer_state" in delivered.columns:
        state_dist = cust_agg.groupby("state").agg(
            customers=(cust_col, "count"),
            total_spend=("total_spend", "sum")
        ).reset_index().sort_values("customers", ascending=False)
        state_dist["customer_share_pct"] = ((state_dist["customers"] / max(total_unique, 1)) * 100).round(2)
    else:
        state_dist = pd.DataFrame()

    return CustomerOverview(
        total_unique_customers=total_unique,
        one_time_buyers=one_time,
        repeat_buyers=repeat,
        repeat_buyer_rate=repeat_rate,
        avg_customer_lifetime_value=avg_clv,
        avg_orders_per_customer=avg_orders,
        acquisition_trend=acquisition,
        frequency_distribution=freq_bins,
        customer_state_distribution=state_dist
    )
