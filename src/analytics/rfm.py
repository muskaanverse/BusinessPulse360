"""
BusinessPulse 360: RFM Customer Segmentation Engine
Calculates Recency, Frequency, and Monetary scores and maps customers into
actionable behavioral cohorts with tailored retention playbooks.
"""

from dataclasses import dataclass
from typing import Dict, List, Any, Tuple
import pandas as pd
import numpy as np


@dataclass
class RFMSegmentSummary:
    segment_name: str
    customer_count: int
    customer_pct: float
    total_revenue: float
    revenue_pct: float
    avg_recency_days: float
    avg_frequency: float
    avg_monetary: float
    action_playbook: str


@dataclass
class RFMAnalysisResult:
    customer_rfm_df: pd.DataFrame
    segment_summary: List[RFMSegmentSummary]
    summary_df: pd.DataFrame
    reference_date: str


SEGMENT_PLAYBOOKS = {
    "Champions": "VIP concierge perks, exclusive early access to product launches, and loyalty reward tiers. Do not spam with discounts.",
    "Loyal Customers": "Cross-sell relevant complementary categories, encourage referrals, and offer tiered loyalty membership.",
    "Potential Loyalists": "Offer bundle incentives, recommend popular items, and incentivize second/third purchase with limited-time coupons.",
    "New Customers": "Send welcoming onboarding emails, product usage tips, and follow up within 14 days to build purchase habit.",
    "Promising": "Re-engage with personalized product recommendations and showcase top customer reviews.",
    "At Risk": "Send targeted re-activation offers with substantial discount, highlight new arrivals since last visit, and request satisfaction feedback.",
    "Cannot Lose Them": "Aggressive win-back campaigns, executive reach-out, or survey to address why they departed.",
    "Hibernating": "Low-cost automated email sequences with clearance discounts. Avoid heavy ad spend."
}


def perform_rfm_segmentation(df: pd.DataFrame) -> RFMAnalysisResult:
    """
    Executes RFM segmentation on delivered order records.
    """
    if df is None or df.empty:
        empty_df = pd.DataFrame()
        return RFMAnalysisResult(empty_df, [], empty_df, "")

    cust_col = "customer_unique_id" if "customer_unique_id" in df.columns else "customer_id"
    price_col = "total_price" if "total_price" in df.columns else "total_order_value"
    date_col = "order_purchase_timestamp"

    delivered = df[df["order_status"] == "delivered"].copy()
    if delivered.empty:
        delivered = df.copy()

    delivered = delivered.dropna(subset=[date_col]).copy()
    delivered[date_col] = pd.to_datetime(delivered[date_col])

    # Reference date is 1 day after the latest transaction in the dataset
    ref_date = delivered[date_col].max() + pd.Timedelta(days=1)

    # 1. Base RFM Aggregation per Customer
    rfm = delivered.groupby(cust_col).agg(
        recency=(date_col, lambda x: (ref_date - x.max()).days),
        frequency=("order_id", "nunique"),
        monetary=(price_col, "sum")
    ).reset_index()

    rfm["monetary"] = rfm["monetary"].round(2)

    # 2. Quintile Scoring (1 to 5)
    # Recency: Lower days = Higher Score (5 is best)
    try:
        # Use rank(method='first') to handle ties without throwing BinEdge errors
        rfm["r_score"] = pd.qcut(rfm["recency"].rank(method="first"), q=5, labels=[5, 4, 3, 2, 1]).astype(int)
    except Exception:
        rfm["r_score"] = 3

    # Frequency: Higher frequency = Higher Score
    try:
        rfm["f_score"] = pd.qcut(rfm["frequency"].rank(method="first"), q=5, labels=[1, 2, 3, 4, 5]).astype(int)
    except Exception:
        rfm["f_score"] = 3

    # Monetary: Higher spend = Higher Score
    try:
        rfm["m_score"] = pd.qcut(rfm["monetary"].rank(method="first"), q=5, labels=[1, 2, 3, 4, 5]).astype(int)
    except Exception:
        rfm["m_score"] = 3

    # Combined RFM string and aggregate score
    rfm["rfm_score_str"] = (
        rfm["r_score"].astype(str) + rfm["f_score"].astype(str) + rfm["m_score"].astype(str)
    )
    rfm["fm_score"] = rfm["f_score"] + rfm["m_score"]

    # 3. Rule-Based Segment Classification
    def assign_segment(row):
        r = row["r_score"]
        fm = row["fm_score"]
        f = row["f_score"]

        if r >= 4 and fm >= 8:
            return "Champions"
        if r >= 3 and fm >= 6:
            return "Loyal Customers"
        if r >= 4 and f <= 2:
            return "New Customers"
        if r >= 3 and 4 <= fm <= 6:
            return "Potential Loyalists"
        if r == 2 and fm >= 4:
            return "At Risk"
        if r == 1 and fm >= 5:
            return "Cannot Lose Them"
        if r <= 2 and fm < 4:
            return "Hibernating"
        return "Promising"

    rfm["segment"] = rfm.apply(assign_segment, axis=1)

    # 4. Segment Summary Breakdown
    total_cust = len(rfm)
    total_rev = float(rfm["monetary"].sum())

    summary_rows = []
    agg_df = rfm.groupby("segment").agg(
        customer_count=(cust_col, "count"),
        total_revenue=("monetary", "sum"),
        avg_recency=("recency", "mean"),
        avg_frequency=("frequency", "mean"),
        avg_monetary=("monetary", "mean")
    ).reset_index()

    for _, row in agg_df.iterrows():
        seg = row["segment"]
        cnt = int(row["customer_count"])
        rev = round(float(row["total_revenue"]), 2)
        summary_rows.append(RFMSegmentSummary(
            segment_name=seg,
            customer_count=cnt,
            customer_pct=round((cnt / max(total_cust, 1)) * 100, 2),
            total_revenue=rev,
            revenue_pct=round((rev / max(total_rev, 1.0)) * 100, 2),
            avg_recency_days=round(float(row["avg_recency"]), 1),
            avg_frequency=round(float(row["avg_frequency"]), 2),
            avg_monetary=round(float(row["avg_monetary"]), 2),
            action_playbook=SEGMENT_PLAYBOOKS.get(seg, "Monitor customer engagement.")
        ))

    # Sort summary by revenue contribution
    summary_rows.sort(key=lambda s: s.total_revenue, reverse=True)

    summary_df = pd.DataFrame([
        {
            "Segment": s.segment_name,
            "Customers": s.customer_count,
            "Customer Share (%)": s.customer_pct,
            "Revenue ($)": s.total_revenue,
            "Revenue Share (%)": s.revenue_pct,
            "Avg Recency (Days)": s.avg_recency_days,
            "Avg Orders": s.avg_frequency,
            "Avg Spend ($)": s.avg_monetary,
            "Recommended Playbook": s.action_playbook
        }
        for s in summary_rows
    ])

    return RFMAnalysisResult(
        customer_rfm_df=rfm,
        segment_summary=summary_rows,
        summary_df=summary_df,
        reference_date=ref_date.strftime("%Y-%m-%d")
    )
