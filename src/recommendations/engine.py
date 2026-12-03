"""
BusinessPulse 360: Rule-Based Recommendation Engine
Scans actual calculated analytical metrics against configurable business thresholds.
Outputs verifiable, evidence-based alerts with factual observations and actionable playbooks.
"""

from typing import List, Dict, Any, Optional
import os
import pandas as pd
from .rules import BusinessAlert, AlertSeverity, AlertCategory


class RecommendationEngine:
    """
    Evaluates calculated business metrics and generates structured, evidence-backed alerts.
    """

    def __init__(self, thresholds: Optional[Dict[str, float]] = None):
        # Configurable business thresholds with sensible industry defaults
        defaults = {
            "revenue_decline_pct": float(os.getenv("ALERT_REVENUE_DECLINE_PCT", "15.0")),
            "min_repeat_rate_pct": float(os.getenv("ALERT_MIN_REPEAT_RATE_PCT", "5.0")),
            "max_late_delivery_pct": float(os.getenv("ALERT_MAX_LATE_DELIVERY_PCT", "8.0")),
            "min_review_score": float(os.getenv("ALERT_MIN_REVIEW_SCORE", "3.8")),
            "category_concentration_pct": float(os.getenv("ALERT_CATEGORY_CONCENTRATION_PCT", "40.0")),
            "max_at_risk_customer_pct": float(os.getenv("ALERT_MAX_AT_RISK_CUSTOMER_PCT", "20.0")),
            "max_freight_ratio_pct": float(os.getenv("ALERT_MAX_FREIGHT_RATIO_PCT", "25.0"))
        }
        if thresholds:
            defaults.update(thresholds)
        self.thresholds = defaults

    def evaluate(
        self,
        kpis: Any,
        sales_intel: Any,
        customer_overview: Any,
        rfm_result: Any,
        product_intel: Any,
        seller_intel: Any,
        delivery_intel: Any
    ) -> List[BusinessAlert]:
        alerts: List[BusinessAlert] = []

        # ----------------------------------------------------------------------
        # RULE 1: Revenue Decline Alert
        # ----------------------------------------------------------------------
        if kpis.revenue_growth_pct is not None:
            threshold = -abs(self.thresholds["revenue_decline_pct"])
            if kpis.revenue_growth_pct <= threshold:
                alerts.append(BusinessAlert(
                    id="ALERT_REV_001",
                    title="Significant Month-over-Month Revenue Contraction",
                    severity=AlertSeverity.HIGH if kpis.revenue_growth_pct <= -25.0 else AlertSeverity.MEDIUM,
                    category=AlertCategory.REVENUE,
                    observed_metric=f"{kpis.revenue_growth_pct:+.1f}% MoM Growth",
                    threshold=f"Decline <= {threshold:.1f}%",
                    observed_fact=f"Monthly revenue dropped by {abs(kpis.revenue_growth_pct):.1f}% in the latest comparative period.",
                    possible_explanation="Could stem from seasonal post-holiday normalization, reduced marketing acquisition spend, or catalog supply shortages.",
                    recommended_action="Conduct weekly cohort acquisition audits, verify inventory levels of top 5 revenue-generating categories, and trigger targeted win-back email flows.",
                    supporting_metric_value=kpis.revenue_growth_pct,
                    supporting_metric_name="MoM Revenue Growth (%)"
                ))

        # Check for historical decline streaks in sales intelligence
        if sales_intel and sales_intel.decline_periods:
            worst_decline = min(sales_intel.decline_periods, key=lambda d: d.drop_pct)
            if worst_decline.drop_pct <= -20.0:
                alerts.append(BusinessAlert(
                    id="ALERT_REV_002",
                    title=f"Historical Revenue Slump Detected ({worst_decline.period})",
                    severity=AlertSeverity.MEDIUM,
                    category=AlertCategory.REVENUE,
                    observed_metric=f"{worst_decline.drop_pct:.1f}% drop",
                    threshold="Historical drops > 20%",
                    observed_fact=f"Revenue fell from ${worst_decline.previous_value:,.2f} to ${worst_decline.current_value:,.2f} during {worst_decline.period}.",
                    possible_explanation="Regional postal strikes, seasonal demand lulls, or abrupt seller stockouts in primary Brazilian states.",
                    recommended_action="Cross-reference order cancellation spikes and regional seller active counts during this interval to identify systemic vulnerabilities.",
                    supporting_metric_value=worst_decline.drop_pct,
                    supporting_metric_name="Peak Historical Drop (%)"
                ))

        # ----------------------------------------------------------------------
        # RULE 2: Low Customer Repeat Rate Alert
        # ----------------------------------------------------------------------
        repeat_rate = kpis.repeat_customer_rate
        min_repeat = self.thresholds["min_repeat_rate_pct"]
        if repeat_rate < min_repeat:
            alerts.append(BusinessAlert(
                id="ALERT_RET_001",
                title="Low Customer Retention & High One-Time Buyer Dependency",
                severity=AlertSeverity.HIGH if repeat_rate < 3.0 else AlertSeverity.MEDIUM,
                category=AlertCategory.CUSTOMER,
                observed_metric=f"{repeat_rate:.1f}% Repeat Buyer Rate",
                threshold=f"Benchmark >= {min_repeat:.1f}%",
                observed_fact=f"Only {repeat_rate:.1f}% of unique customers have placed more than one completed order. The business relies on continuous new-customer acquisition.",
                possible_explanation="Lack of post-purchase engagement workflows, extended delivery fulfillment times causing friction, or absence of loyalty incentive programs.",
                recommended_action="Implement automated 14-day and 30-day post-delivery email triggers with personalized replenishment offers and introduce a customer loyalty points mechanism.",
                supporting_metric_value=repeat_rate,
                supporting_metric_name="Repeat Customer Rate (%)"
            ))

        # ----------------------------------------------------------------------
        # RULE 3: Operational Delivery & Late Delivery Rate Alert
        # ----------------------------------------------------------------------
        if delivery_intel:
            late_rate = delivery_intel.late_rate_pct
            max_late = self.thresholds["max_late_delivery_pct"]
            if late_rate > max_late:
                alerts.append(BusinessAlert(
                    id="ALERT_OPS_001",
                    title="Elevated Late Delivery Rate Impairing SLA Compliance",
                    severity=AlertSeverity.HIGH if late_rate > 15.0 else AlertSeverity.MEDIUM,
                    category=AlertCategory.OPERATIONS,
                    observed_metric=f"{late_rate:.1f}% Late Deliveries",
                    threshold=f"Operational SLA <= {max_late:.1f}%",
                    observed_fact=f"{delivery_intel.late_orders:,} out of {delivery_intel.delivered_orders:,} delivered orders ({late_rate:.1f}%) were fulfilled past the promised carrier date.",
                    possible_explanation="Carrier partner logistics friction, long transit distances from SP hub to distant states, or seller handling dispatch bottlenecks.",
                    recommended_action="Enforce strict 48-hour seller dispatch SLAs, establish regional fulfillment partnerships, and dynamically pad estimated delivery dates for remote states.",
                    supporting_metric_value=late_rate,
                    supporting_metric_name="Late Delivery Rate (%)"
                ))

        # ----------------------------------------------------------------------
        # RULE 4: Category Review Quality & Satisfaction Risk
        # ----------------------------------------------------------------------
        if product_intel and not product_intel.category_summary.empty:
            cat_df = product_intel.category_summary
            if "avg_review" in cat_df.columns:
                low_review_cats = cat_df[
                    (cat_df["avg_review"] < self.thresholds["min_review_score"]) & (cat_df["orders"] >= 15)
                ]
                if not low_review_cats.empty:
                    worst_cat = low_review_cats.sort_values("avg_review").iloc[0]
                    cat_name = worst_cat.get("category_name", "Unknown")
                    cat_rating = float(worst_cat["avg_review"])
                    alerts.append(BusinessAlert(
                        id="ALERT_CAT_001",
                        title=f"Customer Dissatisfaction Risk in Category: '{cat_name}'",
                        severity=AlertSeverity.MEDIUM,
                        category=AlertCategory.CATALOG,
                        observed_metric=f"{cat_rating:.2f} Stars Average",
                        threshold=f"Target >= {self.thresholds['min_review_score']:.1f} Stars",
                        observed_fact=f"Category '{cat_name}' has an average review score of {cat_rating:.2f} across {int(worst_cat['orders'])} orders.",
                        possible_explanation="Misleading product catalog descriptions, fragile goods suffering transit damage, or inferior merchant item quality.",
                        recommended_action="Audit seller product specifications, inspect packaging standards for fragile merchandise, and temporarily suppress low-scoring SKUs.",
                        supporting_metric_value=cat_rating,
                        supporting_metric_name="Category Avg Review Rating"
                    ))

        # ----------------------------------------------------------------------
        # RULE 5: Revenue Concentration Risk (Top Categories)
        # ----------------------------------------------------------------------
        if product_intel and not product_intel.top_categories.empty:
            top_3_share = product_intel.top_categories.head(3)["revenue_share_pct"].sum()
            max_conc = self.thresholds["category_concentration_pct"]
            if top_3_share >= max_conc:
                top_names = ", ".join(product_intel.top_categories.head(3)["category_name"].tolist())
                alerts.append(BusinessAlert(
                    id="ALERT_CONC_001",
                    title="Revenue Concentration Risk in Top 3 Categories",
                    severity=AlertSeverity.MEDIUM,
                    category=AlertCategory.CATALOG,
                    observed_metric=f"{top_3_share:.1f}% Revenue Share",
                    threshold=f"Risk Threshold >= {max_conc:.1f}%",
                    observed_fact=f"Top 3 product categories ({top_names}) account for {top_3_share:.1f}% of total enterprise gross revenue.",
                    possible_explanation="Catalog over-reliance on limited product departments, creating vulnerability to category-specific supply shocks or demand shifts.",
                    recommended_action="Diversify promotional investments into emerging mid-tier categories and recruit verified sellers in adjacent product niches.",
                    supporting_metric_value=top_3_share,
                    supporting_metric_name="Top 3 Categories Revenue Share (%)"
                ))

        # ----------------------------------------------------------------------
        # RULE 6: At-Risk & Hibernating Customer Segment Surge
        # ----------------------------------------------------------------------
        if rfm_result and rfm_result.summary_df is not None and not rfm_result.summary_df.empty:
            rfm_sum = rfm_result.summary_df
            at_risk_row = rfm_sum[rfm_sum["Segment"].isin(["At Risk", "Cannot Lose Them"])]
            if not at_risk_row.empty:
                at_risk_share = at_risk_row["Customer Share (%)"].sum()
                at_risk_rev = at_risk_row["Revenue ($)"].sum()
                max_at_risk = self.thresholds["max_at_risk_customer_pct"]
                if at_risk_share >= max_at_risk:
                    alerts.append(BusinessAlert(
                        id="ALERT_RFM_001",
                        title="Substantial Share of High-Value Buyers Drifting At-Risk",
                        severity=AlertSeverity.HIGH,
                        category=AlertCategory.CUSTOMER,
                        observed_metric=f"{at_risk_share:.1f}% At-Risk Customers",
                        threshold=f"Risk Cap >= {max_at_risk:.1f}%",
                        observed_fact=f"{at_risk_share:.1f}% of customers (historically generating ${at_risk_rev:,.2f}) have not made a purchase in recent months.",
                        possible_explanation="Customer churn resulting from lapse in communication, unaddressed delivery grievances, or competitor pricing.",
                        recommended_action="Deploy an automated Win-Back sequence with targeted incentives and an executive customer feedback questionnaire.",
                        supporting_metric_value=at_risk_share,
                        supporting_metric_name="At-Risk Customer Share (%)"
                    ))

        # ----------------------------------------------------------------------
        # RULE 7: Freight Friction Ratio
        # ----------------------------------------------------------------------
        if kpis.freight_ratio > self.thresholds["max_freight_ratio_pct"]:
            alerts.append(BusinessAlert(
                id="ALERT_OPS_002",
                title="High Freight-to-Merchandise Friction Ratio",
                severity=AlertSeverity.LOW,
                category=AlertCategory.OPERATIONS,
                observed_metric=f"{kpis.freight_ratio:.1f}% Freight Ratio",
                threshold=f"Friction Cap <= {self.thresholds['max_freight_ratio_pct']:.1f}%",
                observed_fact=f"Shipping and freight charges constitute {kpis.freight_ratio:.1f}% of total order value (${kpis.total_freight:,.2f} freight vs ${kpis.total_revenue:,.2f} revenue).",
                possible_explanation="High inter-state shipping distances across Brazil and parcel-level fulfillment without cargo consolidation.",
                recommended_action="Evaluate subsidized flat-rate shipping for baskets over $150 to reduce cart abandonment and negotiate regional micro-hub shipping tiers.",
                supporting_metric_value=kpis.freight_ratio,
                supporting_metric_name="Freight Ratio (%)"
            ))

        return alerts
