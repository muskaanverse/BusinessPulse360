"""
BusinessPulse 360: Executive KPI Calculation Engine
Calculates high-level business indicators and period-over-period deltas.
"""

from dataclasses import dataclass
from typing import Optional, Tuple
import pandas as pd
import numpy as np


@dataclass
class ExecutiveKPIs:
    total_revenue: float
    total_orders: int
    unique_customers: int
    average_order_value: float
    repeat_customer_rate: float
    average_review_score: float
    delivered_order_rate: float
    average_delivery_days: float
    total_freight: float
    freight_ratio: float
    # Period-over-period comparison deltas (MoM)
    revenue_growth_pct: Optional[float] = None
    orders_growth_pct: Optional[float] = None
    aov_growth_pct: Optional[float] = None


def calculate_executive_kpis(df: pd.DataFrame) -> ExecutiveKPIs:
    """
    Computes key performance indicators from the unified orders DataFrame.
    Filters to delivered orders for revenue calculations to avoid inflating GMV.
    """
    if df is None or df.empty:
        return ExecutiveKPIs(0.0, 0, 0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0)

    total_orders = int(df["order_id"].nunique())
    
    # Customer unique identifier: prefer customer_unique_id if available, fallback to customer_id
    cust_col = "customer_unique_id" if "customer_unique_id" in df.columns else "customer_id"
    unique_customers = int(df[cust_col].nunique())

    # Filter to completed/delivered orders for revenue metrics
    delivered_df = df[df["order_status"] == "delivered"]
    delivered_orders = int(delivered_df["order_id"].nunique())
    delivered_order_rate = round((delivered_orders / max(total_orders, 1)) * 100, 2)

    # Use total_price (item merchandise value) or total_order_value
    price_col = "total_price" if "total_price" in df.columns else "total_order_value"
    freight_col = "total_freight" if "total_freight" in df.columns else None

    total_revenue = float(delivered_df[price_col].sum()) if not delivered_df.empty else 0.0
    total_freight = float(delivered_df[freight_col].sum()) if (freight_col and not delivered_df.empty) else 0.0
    
    freight_ratio = round((total_freight / max(total_revenue, 1.0)) * 100, 2)
    average_order_value = round(total_revenue / max(delivered_orders, 1), 2)

    # Repeat customer calculation: customers with > 1 completed order
    orders_per_cust = delivered_df.groupby(cust_col)["order_id"].nunique()
    repeat_cust_count = int((orders_per_cust > 1).sum())
    repeat_customer_rate = round((repeat_cust_count / max(unique_customers, 1)) * 100, 2)

    # Average review score
    avg_review = 0.0
    if "review_score" in df.columns:
        reviews_series = df["review_score"].dropna()
        if not reviews_series.empty:
            avg_review = round(float(reviews_series.mean()), 2)

    # Average delivery days (from purchase timestamp to customer delivery)
    avg_delivery_days = 0.0
    if "delivery_duration_days" in delivered_df.columns:
        valid_duration = delivered_df["delivery_duration_days"].dropna()
        # Drop negative or extreme outliers > 120 days
        valid_duration = valid_duration[(valid_duration >= 0) & (valid_duration <= 120)]
        if not valid_duration.empty:
            avg_delivery_days = round(float(valid_duration.mean()), 1)

    # Month-over-Month Growth Deltas
    rev_growth, ord_growth, aov_growth = _calculate_mom_deltas(delivered_df, price_col)

    return ExecutiveKPIs(
        total_revenue=round(total_revenue, 2),
        total_orders=total_orders,
        unique_customers=unique_customers,
        average_order_value=average_order_value,
        repeat_customer_rate=repeat_customer_rate,
        average_review_score=avg_review,
        delivered_order_rate=delivered_order_rate,
        average_delivery_days=avg_delivery_days,
        total_freight=round(total_freight, 2),
        freight_ratio=freight_ratio,
        revenue_growth_pct=rev_growth,
        orders_growth_pct=ord_growth,
        aov_growth_pct=aov_growth
    )


def _calculate_mom_deltas(
    delivered_df: pd.DataFrame, price_col: str
) -> Tuple[Optional[float], Optional[float], Optional[float]]:
    """Calculates growth of the most recent complete month vs previous month."""
    date_col = "order_purchase_timestamp"
    if date_col not in delivered_df.columns or delivered_df.empty:
        return None, None, None

    df_dated = delivered_df.dropna(subset=[date_col]).copy()
    if df_dated.empty:
        return None, None, None

    df_dated["period"] = df_dated[date_col].dt.to_period("M")
    monthly = df_dated.groupby("period").agg(
        revenue=(price_col, "sum"),
        orders=("order_id", "nunique")
    ).sort_index()

    if len(monthly) < 2:
        return None, None, None

    # Compare last two periods
    curr_rev = monthly.iloc[-1]["revenue"]
    prev_rev = monthly.iloc[-2]["revenue"]
    curr_ord = monthly.iloc[-1]["orders"]
    prev_ord = monthly.iloc[-2]["orders"]

    rev_growth = round(((curr_rev - prev_rev) / max(prev_rev, 1.0)) * 100, 2)
    ord_growth = round(((curr_ord - prev_ord) / max(prev_ord, 1)) * 100, 2)

    curr_aov = curr_rev / max(curr_ord, 1)
    prev_aov = prev_rev / max(prev_ord, 1)
    aov_growth = round(((curr_aov - prev_aov) / max(prev_aov, 1.0)) * 100, 2)

    return rev_growth, ord_growth, aov_growth
