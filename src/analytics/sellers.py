"""
BusinessPulse 360: Seller Intelligence Engine
Evaluates vendor delivery compliance, customer satisfaction ratings,
and GMV concentration across the marketplace seller network.
"""

from dataclasses import dataclass
from typing import Dict, Any, Optional
import pandas as pd
import numpy as np


@dataclass
class SellerIntelligence:
    total_sellers: int
    seller_leaderboard: pd.DataFrame
    underperforming_sellers: pd.DataFrame
    seller_summary: pd.DataFrame
    top_sellers_share_pct: float


def calculate_seller_metrics(df: pd.DataFrame) -> SellerIntelligence:
    """
    Computes seller performance, SLA adherence, and customer review scores.
    """
    if df is None or df.empty or "seller_id" not in df.columns:
        empty_df = pd.DataFrame()
        return SellerIntelligence(0, empty_df, empty_df, empty_df, 0.0)

    price_col = "total_price" if "total_price" in df.columns else "total_order_value"
    delivered = df[df["order_status"] == "delivered"].copy()
    if delivered.empty:
        delivered = df.copy()

    # Aggregate by seller
    seller_agg = delivered.groupby("seller_id").agg(
        orders=("order_id", "nunique"),
        revenue=(price_col, "sum"),
        avg_review=("review_score", "mean") if "review_score" in delivered.columns else ("order_id", "count"),
        avg_delivery_days=("delivery_duration_days", "mean") if "delivery_duration_days" in delivered.columns else ("order_id", "count"),
        late_orders=("is_late", "sum") if "is_late" in delivered.columns else ("order_id", "count")
    ).reset_index()

    total_sellers = len(seller_agg)
    total_network_rev = float(seller_agg["revenue"].sum())

    seller_agg["revenue"] = seller_agg["revenue"].round(2)
    seller_agg["revenue_share_pct"] = ((seller_agg["revenue"] / max(total_network_rev, 1.0)) * 100).round(2)

    if "is_late" in delivered.columns:
        seller_agg["late_delivery_rate_pct"] = (
            (seller_agg["late_orders"] / seller_agg["orders"].replace(0, 1)) * 100
        ).round(2)
    else:
        seller_agg["late_delivery_rate_pct"] = 0.0

    if "review_score" in delivered.columns:
        seller_agg["avg_review"] = seller_agg["avg_review"].round(2)
    if "delivery_duration_days" in delivered.columns:
        seller_agg["avg_delivery_days"] = seller_agg["avg_delivery_days"].round(1)

    # Classify Seller Performance
    def classify_seller(row):
        rev = row["revenue"]
        rating = row.get("avg_review", 4.0)
        late = row.get("late_delivery_rate_pct", 0.0)
        orders = row["orders"]

        if orders >= 10 and rating >= 4.2 and late <= 8.0:
            return "Top Performer (Gold Tier)"
        if late > 15.0 or (rating < 3.5 and orders >= 5):
            return "Operational Risk (Underperforming)"
        if orders >= 15:
            return "Consistent Contributor"
        return "Emerging Seller"

    seller_agg["seller_tier"] = seller_agg.apply(classify_seller, axis=1)

    # Leaderboard (Top 15 by Revenue)
    leaderboard = seller_agg.sort_values("revenue", ascending=False).head(15).copy()

    # Underperforming / Risk (High late rate or low review score)
    underperforming = seller_agg[
        (seller_agg["seller_tier"] == "Operational Risk (Underperforming)") & (seller_agg["orders"] >= 5)
    ].sort_values("late_delivery_rate_pct", ascending=False).head(15).copy()

    # Share of top 10 sellers
    top10_rev = seller_agg.sort_values("revenue", ascending=False).head(10)["revenue"].sum()
    top_share = round((top10_rev / max(total_network_rev, 1.0)) * 100, 2)

    return SellerIntelligence(
        total_sellers=total_sellers,
        seller_leaderboard=leaderboard,
        underperforming_sellers=underperforming,
        seller_summary=seller_agg,
        top_sellers_share_pct=top_share
    )
