"""
BusinessPulse 360: Product & Category Intelligence Engine
Analyzes SKU-level and category-level velocity, Pareto distribution,
and sales contribution without conflating revenue with profit.
"""

from dataclasses import dataclass
from typing import Dict, Any, Optional
import pandas as pd
import numpy as np


@dataclass
class ProductIntelligence:
    top_categories: pd.DataFrame
    bottom_categories: pd.DataFrame
    pareto_categories: pd.DataFrame
    category_summary: pd.DataFrame
    top_products: pd.DataFrame


def calculate_product_metrics(df: pd.DataFrame) -> ProductIntelligence:
    """
    Computes merchandise analytics across categories and product lines.
    """
    if df is None or df.empty:
        empty_df = pd.DataFrame()
        return ProductIntelligence(empty_df, empty_df, empty_df, empty_df, empty_df)

    price_col = "total_price" if "total_price" in df.columns else "total_order_value"
    cat_col = "category_name" if "category_name" in df.columns else "product_category_name"

    delivered = df[df["order_status"] == "delivered"].copy()
    if delivered.empty:
        delivered = df.copy()

    # Category Level Performance
    if cat_col in delivered.columns:
        cat_agg = delivered.groupby(cat_col).agg(
            revenue=(price_col, "sum"),
            orders=("order_id", "nunique"),
            avg_order_value=(price_col, "mean"),
            avg_review=("review_score", "mean") if "review_score" in delivered.columns else ("order_id", "count"),
            avg_delivery_days=("delivery_duration_days", "mean") if "delivery_duration_days" in delivered.columns else ("order_id", "count")
        ).reset_index().sort_values("revenue", ascending=False)

        total_cat_rev = float(cat_agg["revenue"].sum())
        cat_agg["revenue_share_pct"] = ((cat_agg["revenue"] / max(total_cat_rev, 1.0)) * 100).round(2)
        cat_agg["revenue"] = cat_agg["revenue"].round(2)
        cat_agg["avg_order_value"] = cat_agg["avg_order_value"].round(2)

        if "review_score" in delivered.columns:
            cat_agg["avg_review"] = cat_agg["avg_review"].round(2)
        if "delivery_duration_days" in delivered.columns:
            cat_agg["avg_delivery_days"] = cat_agg["avg_delivery_days"].round(1)

        # Pareto 80/20 Cumulative Distribution
        cat_agg["cumulative_revenue"] = cat_agg["revenue"].cumsum().round(2)
        cat_agg["cumulative_pct"] = ((cat_agg["cumulative_revenue"] / max(total_cat_rev, 1.0)) * 100).round(2)
        cat_agg["pareto_class"] = np.where(cat_agg["cumulative_pct"] <= 80.0, "Core (Top 80%)", "Long-Tail (Bottom 20%)")

        top_cats = cat_agg.head(10).copy()
        bottom_cats = cat_agg.tail(10).sort_values("revenue", ascending=True).copy()
        pareto_df = cat_agg.copy()
        summary_df = cat_agg.copy()
    else:
        top_cats, bottom_cats, pareto_df, summary_df = (
            pd.DataFrame(), pd.DataFrame(), pd.DataFrame(), pd.DataFrame()
        )

    # SKU / Product ID Level
    prod_col = "primary_product_id" if "primary_product_id" in delivered.columns else "product_id"
    if prod_col in delivered.columns:
        prod_agg = delivered.groupby(prod_col).agg(
            revenue=(price_col, "sum"),
            orders=("order_id", "nunique"),
            category=(cat_col, "first") if cat_col in delivered.columns else ("order_id", "count"),
            avg_price=(price_col, "mean")
        ).reset_index().sort_values("revenue", ascending=False).head(15)
        prod_agg["revenue"] = prod_agg["revenue"].round(2)
        prod_agg["avg_price"] = prod_agg["avg_price"].round(2)
        top_prods = prod_agg
    else:
        top_prods = pd.DataFrame()

    return ProductIntelligence(
        top_categories=top_cats,
        bottom_categories=bottom_cats,
        pareto_categories=pareto_df,
        category_summary=summary_df,
        top_products=top_prods
    )
