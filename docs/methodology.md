# BusinessPulse 360: Analytical Methodology & Mathematical Formulations

## 1. Executive Key Performance Indicators (KPIs)

### 1.1 Gross Merchandise Value (GMV) / Revenue
$$\text{Revenue} = \sum_{i \in \text{Delivered Orders}} \text{Price}_i$$
*Rule:* Only orders with `order_status = 'delivered'` are included in revenue calculations. Canceled, returned, or unfulfilled orders are excluded to prevent revenue overstatement.

### 1.2 Average Order Value (AOV)
$$\text{AOV} = \frac{\text{Total Revenue}}{\text{Total Delivered Orders}}$$
*Edge Case Guardrail:* Implemented using safe division `DIVIDE(Revenue, max(Orders, 1))` to guarantee non-zero denominator handling.

### 1.3 Repeat Customer Rate
$$\text{Repeat Customer Rate} = \frac{\text{Unique Customers with Orders } \ge 2}{\text{Total Unique Customers}} \times 100$$
*Granularity:* Evaluated on `customer_unique_id` (representing the real individual human) rather than `customer_id` (which is assigned per transaction).

### 1.4 On-Time Fulfillment Rate
$$\text{On-Time Delivery Rate} = \frac{\sum [ \text{Delivered Date} \le \text{Estimated Date} ]}{\text{Total Delivered Orders}} \times 100$$

### 1.5 Average Delivery Duration
$$\bar{T}_{\text{delivery}} = \frac{1}{N} \sum_{k=1}^N \left( \text{Delivered Date}_k - \text{Purchase Timestamp}_k \right) \quad [\text{in days}]$$

---

## 2. RFM Segmentation Methodology

RFM analyzes customer behavior across three distinct dimensions:
1. **Recency ($R$):** Days elapsed since the customer's most recent completed order, anchored against reference date $T_{\text{ref}} = \max(\text{Date}) + 1$:
   $$R_i = T_{\text{ref}} - \max(T_{i})$$
2. **Frequency ($F$):** Total number of distinct delivered orders placed by customer $i$:
   $$F_i = \text{Count}(\text{Unique Order IDs}_i)$$
3. **Monetary ($M$):** Aggregate gross dollar value spent by customer $i$:
   $$M_i = \sum \text{Price}_{i}$$

### Scoring Strategy (1 to 5 Quintiles)
- **$R$-Score:** Inverted rank quintiles (lowest recency days receives score 5; highest recency days receives score 1).
- **$F$-Score:** Direct rank quintiles (highest frequency receives score 5).
- **$M$-Score:** Direct rank quintiles (highest monetary spend receives score 5).

### Deterministic Segment Classification Matrix
| Segment Name | Recency ($R$) | Combined ($F + M$) | Strategy Playbook |
|--------------|---------------|-------------------|-------------------|
| **Champions** | $\ge 4$ | $\ge 8$ | VIP rewards, early access, no discount spamming |
| **Loyal Customers** | $\ge 3$ | $\ge 6$ | Cross-sell complementary categories, loyalty perks |
| **Potential Loyalists** | $\ge 3$ | $4 \text{ to } 6$ | Incentivize repeat purchases with bundle discounts |
| **New Customers** | $\ge 4$ | $F \le 2$ | Onboarding series, product education, 14-day check-in |
| **At Risk** | $= 2$ | $\ge 4$ | Aggressive re-activation email, win-back discounts |
| **Cannot Lose Them** | $= 1$ | $\ge 5$ | Personalized outreach, feedback surveys, high discount |
| **Hibernating** | $\le 2$ | $< 4$ | Low-cost automated email campaigns, clearance offers |
| **Promising** | Other | Other | Personalized recommendations, review showcases |

---

## 3. Pareto 80/20 Catalog Concentration Algorithm

1. Aggregate total revenue per product category $c \in C$.
2. Sort categories in descending order of revenue.
3. Compute cumulative running total revenue using rolling window summation:
   $$\text{CumRevenue}_k = \sum_{j=1}^k \text{Revenue}_j$$
4. Compute cumulative percentage:
   $$\text{CumPct}_k = \frac{\text{CumRevenue}_k}{\sum_{c \in C} \text{Revenue}_c} \times 100$$
5. Classify categories where $\text{CumPct}_k \le 80.0\%$ as **Core (Top 80%)** and remaining as **Long-Tail (Bottom 20%)**.
