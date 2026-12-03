"""
BusinessPulse 360: Sales Intelligence Engine
Analyzes sales velocity, periodic growth rates, categorical performance,
geographic distribution, and automated revenue decline detection.
"""

from dataclasses import dataclass
from typing import List, Dict, Any, Optional
import pandas as pd
import numpy as np


@dataclass
class SalesDeclinePeriod:
    period: str
    previous_value: float
    current_value: float
    drop_pct: float
    metric_name: str


@dataclass
class SalesIntelligence:
    monthly_sales: pd.DataFrame
    weekly_sales: pd.DataFrame
    daily_sales: pd.DataFrame
    top_categories: pd.DataFrame
    bottom_categories: pd.DataFrame
    sales_by_state: pd.DataFrame
    payment_method_breakdown: pd.DataFrame
    decline_periods: List[SalesDeclinePeriod]


def calculate_sales_trends(df: pd.DataFrame) -> SalesIntelligence:
    """
    Computes comprehensive sales intelligence metrics from filtered data.
    """
    if df is None or df.empty:
        empty_df = pd.DataFrame()
        return SalesIntelligence(empty_df, empty_df, empty_df, empty_df, empty_df, empty_df, empty_df, [])

    delivered = df[df["order_status"] == "delivered"].copy()
    if delivered.empty:
        delivered = df.copy()

    price_col = "total_price" if "total_price" in delivered.columns else "total_order_value"
    date_col = "order_purchase_timestamp"

    # Ensure datetime
    delivered = delivered.dropna(subset=[date_col]).copy()
    delivered[date_col] = pd.to_datetime(delivered[date_col])

    # 1. Monthly Trends & MoM Growth
    delivered["year_month"] = delivered[date_col].dt.strftime("%Y-%m")
    monthly = delivered.groupby("year_month").agg(
        revenue=(price_col, "sum"),
        orders=("order_id", "nunique"),
        unique_customers=("customer_unique_id" if "customer_unique_id" in delivered.columns else "customer_id", "nunique"),
        avg_freight=("total_freight", "mean") if "total_freight" in delivered.columns else ("order_id", "count")
    ).reset_index().sort_values("year_month")

    monthly["aov"] = (monthly["revenue"] / monthly["orders"]).round(2)
    monthly["prev_revenue"] = monthly["revenue"].shift(1)
    monthly["prev_orders"] = monthly["orders"].shift(1)
    monthly["revenue_growth_pct"] = (
        (monthly["revenue"] - monthly["prev_revenue"]) / monthly["prev_revenue"] * 100
    ).round(2)
    monthly["order_growth_pct"] = (
        (monthly["orders"] - monthly["prev_orders"]) / monthly["prev_orders"] * 100
    ).round(2)

    # 2. Weekly Trends
    delivered["year_week"] = delivered[date_col].dt.strftime("%Y-W%U")
    weekly = delivered.groupby("year_week").agg(
        revenue=(price_col, "sum"),
        orders=("order_id", "nunique")
    ).reset_index().sort_values("year_week")

    # 3. Daily Trends with 7-Day Moving Average
    delivered["order_date"] = delivered[date_col].dt.date
    daily = delivered.groupby("order_date").agg(
        revenue=(price_col, "sum"),
        orders=("order_id", "nunique")
    ).reset_index().sort_values("order_date")
    daily["order_date"] = pd.to_datetime(daily["order_date"])
    daily["moving_avg_7d"] = daily["revenue"].rolling(window=7, min_periods=1).mean().round(2)

    # 4. Category Performance
    cat_col = "category_name" if "category_name" in delivered.columns else "product_category_name"
    if cat_col in delivered.columns:
        cat_perf = delivered.groupby(cat_col).agg(
            revenue=(price_col, "sum"),
            orders=("order_id", "nunique"),
            avg_price=(price_col, "mean")
        ).reset_index().sort_values("revenue", ascending=False)
        total_cat_rev = cat_perf["revenue"].sum()
        cat_perf["revenue_share_pct"] = ((cat_perf["revenue"] / max(total_cat_rev, 1.0)) * 100).round(2)
        top_cats = cat_perf.head(10).copy()
        bottom_cats = cat_perf.tail(10).sort_values("revenue", ascending=True).copy()
    else:
        top_cats, bottom_cats = pd.DataFrame(), pd.DataFrame()

    # 5. Sales by Customer State
    state_col = "customer_state"
    if state_col in delivered.columns:
        sales_by_state = delivered.groupby(state_col).agg(
            revenue=(price_col, "sum"),
            orders=("order_id", "nunique"),
            avg_order_value=(price_col, "mean")
        ).reset_index().sort_values("revenue", ascending=False)
        total_state_rev = sales_by_state["revenue"].sum()
        sales_by_state["share_pct"] = ((sales_by_state["revenue"] / max(total_state_rev, 1.0)) * 100).round(2)
    else:
        sales_by_state = pd.DataFrame()

    # 6. Payment Method Breakdown
    pay_col = "payment_type"
    if pay_col in delivered.columns:
        payment_breakdown = delivered.groupby(pay_col).agg(
            total_value=("total_payment_value" if "total_payment_value" in delivered.columns else price_col, "sum"),
            orders=("order_id", "nunique"),
            avg_installments=("payment_installments", "mean") if "payment_installments" in delivered.columns else ("order_id", "count")
        ).reset_index().sort_values("total_value", ascending=False)
        total_pay = payment_breakdown["total_value"].sum()
        payment_breakdown["share_pct"] = ((payment_breakdown["total_value"] / max(total_pay, 1.0)) * 100).round(2)
    else:
        payment_breakdown = pd.DataFrame()

    # 7. Detect Revenue Declines (> 10% MoM drop)
    decline_periods = detect_sales_declines(monthly, threshold_pct=-10.0)

    return SalesIntelligence(
        monthly_sales=monthly,
        weekly_sales=weekly,
        daily_sales=daily,
        top_categories=top_cats,
        bottom_categories=bottom_cats,
        sales_by_state=sales_by_state,
        payment_method_breakdown=payment_breakdown,
        decline_periods=decline_periods
    )


def detect_sales_declines(monthly_df: pd.DataFrame, threshold_pct: float = -10.0) -> List[SalesDeclinePeriod]:
    """
    Identifies calendar months where revenue or order volume dropped beyond threshold_pct.
    """
    declines = []
    if monthly_df is None or len(monthly_df) < 2:
        return declines

    for idx in range(1, len(monthly_df)):
        growth = monthly_df.iloc[idx]["revenue_growth_pct"]
        if pd.notna(growth) and growth <= threshold_pct:
            declines.append(SalesDeclinePeriod(
                period=str(monthly_df.iloc[idx]["year_month"]),
                previous_value=float(monthly_df.iloc[idx]["prev_revenue"]),
                current_value=float(monthly_df.iloc[idx]["revenue"]),
                drop_pct=float(growth),
                metric_name="Monthly Revenue"
            ))

    return declines
