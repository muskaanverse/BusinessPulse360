# BusinessPulse 360: Comprehensive Engineering & Analytics Project Report

## 1. Executive Summary

**BusinessPulse 360** is an interactive Business Intelligence (BI) and Decision Support System engineered for small and medium-sized e-commerce enterprises. The platform solves the chronic challenge of disconnected operational data by ingesting transactional records, validating data quality, computing core executive KPIs, performing behavioral customer RFM segmentation, and evaluating calculated metrics through a rule-based analytical recommendation engine.

The platform was designed and implemented by a BCA student specializing in AI/ML and Full Stack Development to demonstrate production-grade proficiency across the complete modern Data & BI Analyst stack: **Python**, **Streamlit**, **MySQL 8.0**, **SQLAlchemy**, **Plotly**, **Pandas**, **NumPy**, and **Power BI (DAX)**.

---

## 2. Core Functional Modules

| Module # | Module Name | Core Capabilities |
|----------|-------------|-------------------|
| **Module 1** | Executive Business Overview | High-level KPI cards with MoM/YoY growth deltas, revenue trajectory, state distribution, and payment adoption. |
| **Module 2** | Sales Intelligence & Velocity | Daily/weekly sales curves with 7-day rolling moving averages, top/bottom categories, and automated decline period detector. |
| **Module 3** | Customer 360 & RFM | Behavioral quintile segmentation (Champions, Loyal, At Risk), CLV analysis, and tailored retention playbooks. |
| **Module 4** | Product & Seller Analytics | Pareto 80/20 category revenue distribution, merchant volume leaderboards, and supplier compliance monitoring. |
| **Module 5** | Delivery & Logistics | Order lifecycle funnel, state-by-state delivery delay heatmaps, and review rating correlation impact analysis. |
| **Module 6** | Business Insights & Rules | Rule-based decision engine scanning calculated metrics against configurable thresholds to generate prioritized alerts. |
| **Module 7** | Guided Data Ingestion | 8-step CSV/Excel upload wizard with data profiling, null/duplicate audit, schema mapping, and automated cleaning. |
| **Module 8** | Multi-Format Report Exporter | Generates multi-tab Excel workbooks (`.xlsx`), raw CSV extracts, and print-ready executive HTML/PDF briefs. |

---

## 3. Technology Architecture & Data Flow

```
+---------------------------------------------------------------+
|                    Presentation Layer (UI)                    |
|   Streamlit Multi-Page Framework (Navy/Teal SaaS Theme)       |
|   Plotly Interactive Charts, HTML Metric Cards, Badges        |
+---------------------------------------------------------------+
                               |
                               v
+---------------------------------------------------------------+
|                   Application & Analytics Layer               |
|   - Executive KPIs Engine (src/analytics/kpis.py)             |
|   - Sales Intelligence Engine (src/analytics/sales.py)        |
|   - RFM Segmentation Engine (src/analytics/rfm.py)            |
|   - Recommendation Engine (src/recommendations/engine.py)     |
|   - Data Quality & Cleaner (src/data_processing/)             |
+---------------------------------------------------------------+
                               |
                               v
+---------------------------------------------------------------+
|                       Data Access Layer                       |
|   - Dual-Mode Router (MySQL Live vs Bundled Olist Demo)       |
|   - SQLAlchemy 2.0 Connection Pool & PyMySQL Driver           |
+---------------------------------------------------------------+
                               |
                               v
+---------------------------------------------------------------+
|                     Storage & Persistence                     |
|   - MySQL 8.0 Normalized Relational Database (3NF)            |
|   - Relational CSV Demo Storage (data/olist/)                 |
+---------------------------------------------------------------+
```

---

## 4. Key Engineering Highlights & Best Practices

1. **Zero Fake Metrics:** Strict adherence to business data boundaries. Because the Olist public dataset does not disclose merchant wholesale manufacturing costs, the application reports verifiable Gross Merchandise Value (GMV) rather than fabricated profit.
2. **Defensive Edge Case Handling:** All calculations feature zero-division protection (`DIVIDE(A, max(B, 1))`), empty DataFrame checks, null-safe string operations, and rank-based quantile assignment to avoid bin-edge collisions.
3. **Structured Alert Diagnostics:** Alerts strictly distinguish between *Observed Fact*, *Possible Root Cause Hypothesis*, and *Actionable Recommendation*.
4. **Separation of Concerns:** Business logic, mathematical formulas, and data processing reside strictly in reusable Python modules (`src/`), decoupled from Streamlit frontend view code.
