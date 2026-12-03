# BusinessPulse 360: Dataset Scope, Assumptions & Limitations

To uphold strict analytical integrity and professional credibility, the following technical and contextual limitations of the underlying Olist Brazilian E-Commerce dataset are explicitly disclosed.

---

## 1. Lack of Cost of Goods Sold (COGS) & True Profitability

- **The Limitation:** The public Olist dataset does not record merchant wholesale manufacturing or acquisition costs (COGS), operating overhead, taxes, payment gateway processing fees, or marketplace commission margins.
- **The Analytical Standard:** BusinessPulse 360 explicitly refrains from claiming or fabricating net profit, gross margin, or return on investment (ROI). All top-line metrics are accurately denoted as **Gross Merchandise Value (GMV)**, **Item Revenue**, and **Freight Charges**.
- **Industry Defense:** In an enterprise or private equity interview, fabricating arbitrary profit margins signals poor data governance. Acknowledging data boundaries and analyzing top-line revenue velocity demonstrates senior analytical judgment.

---

## 2. Marketplace Fulfillment Heterogeneity

- **The Limitation:** Olist functions as a marketplace software integrator. Fulfillment is decentralized across hundreds of independent third-party sellers across multiple Brazilian states, who rely on the Brazilian public post office (Correios) and regional private carriers.
- **The Analytical Standard:** Wide variances in delivery times (from 2 days to over 40 days) reflect geographic distance and carrier infrastructure rather than a uniform corporate supply chain.
- **Causation vs. Correlation:** When correlating delivery delays with lower customer review ratings, we note that delayed delivery is a strong predictor of dissatisfaction, but other unmeasured factors (e.g., damaged transit packaging, supplier item defects) may contribute concurrently.

---

## 3. Historical Time Horizon & Recency Anchoring

- **The Limitation:** The core Olist transaction records span from September 2016 through October 2018.
- **The Analytical Standard:** Calculating customer Recency relative to the current wall-clock date would result in 100% of customers appearing as "Lost" or "Hibernating" (with recency > 2,000 days).
- **The Solution:** BusinessPulse 360 anchors customer Recency to a dynamic reference date: $\max(\text{order\_purchase\_timestamp}) + 1\text{ day}$. This accurately captures behavioral recency relative to the operational lifecycle of the business.

---

## 4. Currency and Inflationary Adjustments

- **The Limitation:** All monetary transactions were conducted in Brazilian Real (BRL / R$) during 2017–2018.
- **The Analytical Standard:** Figures are displayed with standard dollar formatting for universal SaaS accessibility without speculative real-time currency conversion or macroeconomic inflation discounting.
