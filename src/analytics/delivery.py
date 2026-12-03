"""
BusinessPulse 360: Delivery & Logistics Analytics Engine
Audits supply chain SLA compliance, transit duration variances,
geographic delivery speed, and customer satisfaction correlations.
"""

from dataclasses import dataclass
from typing import Dict, Any, Optional
import pandas as pd
import numpy as np


@dataclass
class DeliveryIntelligence:
    total_orders: int
    delivered_orders: int
    shipped_orders: int
    canceled_orders: int
    unavailable_orders: int
    on_time_orders: int
    late_orders: int
    on_time_rate_pct: float
    late_rate_pct: float
    avg_delivery_days: float
    avg_estimated_days: float
    avg_variance_days: float
    status_breakdown: pd.DataFrame
    state_delivery_performance: pd.DataFrame
    review_delay_correlation: pd.DataFrame


def calculate_delivery_metrics(df: pd.DataFrame) -> DeliveryIntelligence:
    """
    Computes delivery fulfillment indicators and SLA variances.
    """
    if df is None or df.empty:
        empty_df = pd.DataFrame()
        return DeliveryIntelligence(
            0, 0, 0, 0, 0, 0, 0, 0.0, 0.0, 0.0, 0.0, 0.0,
            empty_df, empty_df, empty_df
        )

    total_orders = int(df["order_id"].nunique())

    # 1. Status Breakdown
    status_counts = df["order_status"].value_counts().reset_index()
    status_counts.columns = ["status", "count"]
    status_counts["percentage"] = ((status_counts["count"] / max(total_orders, 1)) * 100).round(2)

    delivered_count = int((df["order_status"] == "delivered").sum())
    shipped_count = int((df["order_status"] == "shipped").sum())
    canceled_count = int((df["order_status"] == "canceled").sum())
    unavail_count = int((df["order_status"] == "unavailable").sum())

    # 2. SLA & Duration Calculations on Delivered Orders
    delivered_df = df[df["order_status"] == "delivered"].copy()

    if not delivered_df.empty and "delivery_duration_days" in delivered_df.columns:
        valid_duration = delivered_df["delivery_duration_days"].dropna()
        valid_duration = valid_duration[(valid_duration >= 0) & (valid_duration <= 120)]
        avg_del_days = round(float(valid_duration.mean()), 1) if not valid_duration.empty else 0.0
    else:
        avg_del_days = 0.0

    if not delivered_df.empty and "estimated_duration_days" in delivered_df.columns:
        valid_est = delivered_df["estimated_duration_days"].dropna()
        avg_est_days = round(float(valid_est.mean()), 1) if not valid_est.empty else 0.0
    else:
        avg_est_days = 0.0

    avg_variance = round(avg_est_days - avg_del_days, 1)

    if not delivered_df.empty and "is_late" in delivered_df.columns:
        late_count = int(delivered_df["is_late"].sum())
        on_time_count = delivered_count - late_count
        late_rate = round((late_count / max(delivered_count, 1)) * 100, 2)
        on_time_rate = round(100.0 - late_rate, 2)
    else:
        late_count = 0
        on_time_count = delivered_count
        late_rate = 0.0
        on_time_rate = 100.0

    # 3. Delivery Performance by Brazilian State
    state_col = "customer_state"
    if state_col in delivered_df.columns:
        state_agg = delivered_df.groupby(state_col).agg(
            orders=("order_id", "nunique"),
            avg_delivery_days=("delivery_duration_days", "mean"),
            avg_estimated_days=("estimated_duration_days", "mean"),
            late_orders=("is_late", "sum") if "is_late" in delivered_df.columns else ("order_id", "count"),
            avg_rating=("review_score", "mean") if "review_score" in delivered_df.columns else ("order_id", "count")
        ).reset_index().sort_values("orders", ascending=False)

        state_agg["avg_delivery_days"] = state_agg["avg_delivery_days"].round(1)
        state_agg["avg_estimated_days"] = state_agg["avg_estimated_days"].round(1)
        if "is_late" in delivered_df.columns:
            state_agg["late_delivery_rate_pct"] = (
                (state_agg["late_orders"] / state_agg["orders"].replace(0, 1)) * 100
            ).round(2)
        if "review_score" in delivered_df.columns:
            state_agg["avg_rating"] = state_agg["avg_rating"].round(2)
        state_perf = state_agg
    else:
        state_perf = pd.DataFrame()

    # 4. Delivery Delay vs Review Score Correlation Bins
    if not delivered_df.empty and "delay_days" in delivered_df.columns and "review_score" in delivered_df.columns:
        del_reviews = delivered_df.dropna(subset=["delay_days", "review_score"]).copy()

        def bin_delay(days):
            if days <= -5:
                return "1. > 5 Days Early"
            elif days <= 0:
                return "2. On Time (0-4 Days Early)"
            elif days <= 3:
                return "3. 1-3 Days Late"
            elif days <= 7:
                return "4. 4-7 Days Late"
            else:
                return "5. > 7 Days Late"

        del_reviews["delay_bin"] = del_reviews["delay_days"].apply(bin_delay)
        delay_corr = del_reviews.groupby("delay_bin").agg(
            orders=("order_id", "nunique"),
            avg_review_score=("review_score", "mean"),
            pct_5_star=("review_score", lambda x: round((x == 5).sum() / len(x) * 100, 1)),
            pct_1_star=("review_score", lambda x: round((x == 1).sum() / len(x) * 100, 1))
        ).reset_index().sort_values("delay_bin")
        delay_corr["avg_review_score"] = delay_corr["avg_review_score"].round(2)
    else:
        delay_corr = pd.DataFrame()

    return DeliveryIntelligence(
        total_orders=total_orders,
        delivered_orders=delivered_count,
        shipped_orders=shipped_count,
        canceled_orders=canceled_count,
        unavailable_orders=unavail_count,
        on_time_orders=on_time_count,
        late_orders=late_count,
        on_time_rate_pct=on_time_rate,
        late_rate_pct=late_rate,
        avg_delivery_days=avg_del_days,
        avg_estimated_days=avg_est_days,
        avg_variance_days=avg_variance,
        status_breakdown=status_counts,
        state_delivery_performance=state_perf,
        review_delay_correlation=delay_corr
    )
