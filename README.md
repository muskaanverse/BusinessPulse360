# ⚡ BusinessPulse 360
### Advanced Business Intelligence & Decision Support System

[![Python Version](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![Framework](https://img.shields.io/badge/Framework-Streamlit-red.svg)](https://streamlit.io/)
[![Database](https://img.shields.io/badge/Database-MySQL%208.0-orange.svg)](https://www.mysql.com/)
[![ORM](https://img.shields.io/badge/ORM-SQLAlchemy%202.0-red.svg)](https://www.sqlalchemy.org/)
[![Visualization](https://img.shields.io/badge/Charts-Plotly-teal.svg)](https://plotly.com/)
[![BI Tool](https://img.shields.io/badge/BI-Power%20BI%20%26%20DAX-yellow.svg)](https://powerbi.microsoft.com/)
[![Code Style](https://img.shields.io/badge/Code%20Quality-Verified-brightgreen.svg)]()

> **Turn Business Data Into Better Decisions.**
>
> An enterprise-grade Business Intelligence and Decision Support System engineered to help small and medium-sized e-commerce enterprises understand revenue trends, customer lifetime dynamics, catalog velocity, and supply chain logistics.

---

## 📌 Executive Overview

**BusinessPulse 360** bridges the gap between raw database transactions and executive business strategy. Built as an industry-oriented portfolio system for **Data Analyst**, **Business Analyst**, and **BI Analyst** roles, it goes beyond static college dashboards to deliver a production-grade analytics product.

The platform includes:
- **Dual Data Mode:** Out-of-the-box **Built-in Olist Demo Mode** (allowing recruiters to explore the app instantly without setup) and **Live MySQL Database Mode** via SQLAlchemy.
- **8 Modular Business Pages:** Spanning Executive Overview, Sales Intelligence, Customer 360, Product & Seller Intelligence, Delivery Analytics, Rule-Based Recommendations, Guided Data Upload, and Report Generation.
- **Behavioral RFM Segmentation:** Recency, Frequency, and Monetary quintile analysis with tailored customer lifecycle playbooks.
- **Rule-Based Recommendation Engine:** Evaluates active business metrics against configurable thresholds to generate prioritized alerts distinguishing *Observed Facts*, *Root Cause Hypotheses*, and *Actionable Playbooks*.
- **Advanced SQL Analytics Library:** Production queries demonstrating CTEs, multi-table joins, and window functions (`LAG`, `NTILE`, `DENSE_RANK`, running totals).
- **Power BI Companion Deliverable:** 25+ verified DAX measures, dimensional Star Schema data model documentation, and dashboard build guides.

---

## 🛠️ Technology Stack

| Layer | Technologies |
|---|---|
| **Frontend & UI** | Python, Streamlit, Custom SaaS Theme, Plotly Express & Graph Objects |
| **Data Processing & Analytics** | Pandas, NumPy, Scikit-learn (Feature modeling) |
| **Database & Persistence** | MySQL 8.0, SQLAlchemy 2.0, PyMySQL |
| **Data Ingestion & Quality** | OpenPyXL (Excel), CSV engine, Custom DataValidator & DataCleaner |
| **Business Intelligence** | Power BI Desktop, DAX (Data Analysis Expressions), Star Schema Modeling |
| **Testing & Quality Assurance** | Pytest, Defensive type conversion, Zero-division guardrails |

---

## 🏛️ System Architecture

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

## 📊 Application Modules Walkthrough

### Module 1: Executive Business Overview (`pages/1_Executive_Overview.py`)
- **Key KPIs:** Gross Revenue (GMV), Total Orders, Unique Customers, Average Order Value (AOV), Repeat Customer Rate, Review Score, Delivered Order Rate, Average Delivery Speed.
- **Features:** Period-over-Period MoM/YoY growth deltas, revenue trajectory charts, state-level revenue distribution, and payment method breakdown.

### Module 2: Sales Intelligence (`pages/2_Sales_Intelligence.py`)
- **Trends:** Daily revenue with 7-day rolling moving average, weekly sales concentration, and monthly MoM growth curves.
- **Automated Decline Detector:** Identifies and highlights historical intervals experiencing sharp revenue drops (>10% MoM).
- **SQL Showcase:** Demonstrates CTEs and `LAG()` window functions.

### Module 3: Customer 360 & RFM Segmentation (`pages/3_Customer_360.py`)
- **Metrics:** Customer acquisition velocity, purchase frequency distribution, and repeat buyer economics.
- **RFM Matrix:** Recency, Frequency, and Monetary scoring via statistical quintiles (1-5).
- **Cohorts:** Champions, Loyal Customers, Potential Loyalists, New Customers, At Risk, Cannot Lose Them, Hibernating, and Promising.
- **Action Playbooks:** Tailored marketing and retention strategies per segment.

### Module 4: Product & Seller Intelligence (`pages/4_Product_Seller_Analytics.py`)
- **Pareto 80/20 Analysis:** Identifies the core 20% of product categories driving 80% of enterprise revenue using cumulative window functions.
- **Seller Matrix:** GMV leaderboards, seller SLA fulfillment delay rates, and operational risk seller identification.

### Module 5: Delivery & Operational Logistics (`pages/5_Operations_Analytics.py`)
- **Fulfillment Funnel:** Orders delivered, in-transit, canceled, and unavailable.
- **Regional Performance:** State-by-state delivery delay heatmap and SLA variances.
- **Satisfaction Correlation:** Analyzes the collapse of 5-star customer review ratings when deliveries run late, with clear causal disclosures.

### Module 6: Business Insights & Recommendations (`pages/6_Business_Insights.py`)
- **Rule Engine:** Programmatically inspects calculated metrics against configurable thresholds.
- **Structured Alerts:** Each alert includes Title, Severity (High/Medium/Low), Observed Fact, Possible Root Cause Hypothesis, and Actionable Playbook.

### Module 7: Guided Data Ingestion & Quality Suite (`pages/7_Data_Upload.py`)
- **8-Step Workflow:** Upload -> Preview -> Profile -> Quality Audit (Nulls, Duplicates, Invalid Values) -> Schema Mapping -> Cleaning Suggestions -> Ingestion -> Analytics.
- **Templates:** Downloadable CSV and Excel templates for Sales, Orders, Customers, and Products.

### Module 8: Multi-Format Report Generator (`pages/8_Report_Generator.py`)
- **Exports:** Multi-tab formatted Excel workbooks (`.xlsx`), raw CSV extracts, and print-ready executive HTML/PDF briefs.

---

## 🗄️ Database Design & SQL Query Library

The relational database (`database/schema.sql` and `database/relationships.sql`) models 8 core Olist entities in 3NF with foreign keys and indexes.

The accompanying SQL library (`database/analytics_queries.sql`) showcases 12 production-grade queries demonstrating:
- Common Table Expressions (CTEs)
- Window Functions: `LAG()`, `NTILE(5)`, `DENSE_RANK()`, `ROW_NUMBER()`, and rolling cumulative frames (`ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`)
- Multi-table `INNER JOIN` and `LEFT JOIN` aggregations
- Conditional grouping via `CASE WHEN`

---

## 📈 Power BI Companion Deliverables

Located in `powerbi/`:
- `powerbi/dax_measures.md`: Over 25 documented DAX formulas (`CALCULATE`, `DIVIDE`, `SAMEPERIODLASTYEAR`, `DATESINPERIOD`, `TOTALYTD`).
- `powerbi/data_model.md`: Full Star Schema architecture, dimensional relationships, cardinalities, and DAX `CALENDARAUTO()` calendar definition.
- `powerbi/dashboard_guide.md`: Step-by-step layout guide for assembling the 5-page Power BI report.

---

## 🚀 Installation & Local Setup

### 1. Prerequisites
- Python 3.10 or higher
- Git
- MySQL 8.0 (Optional — the app runs in full Built-in Demo Mode without MySQL)

### 2. Clone and Setup Environment
```bash
git clone https://github.com/your-username/BusinessPulse360.git
cd BusinessPulse360

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Configure Environment Variables
Copy `.env.example` to `.env`:
```bash
cp .env.example .env
```
To run in **Built-in Demo Mode**, leave `APP_MODE=demo`. To connect to live MySQL, configure your credentials:
```env
APP_MODE=mysql
DB_HOST=localhost
DB_PORT=3306
DB_NAME=businesspulse360
DB_USER=root
DB_PASSWORD=your_password
```

### 4. (Optional) Initialize MySQL Database
```bash
mysql -u root -p < database/schema.sql
mysql -u root -p < database/relationships.sql

# Seed data into MySQL
python database/seed_data.py --mysql
```

### 5. Launch the Application
```bash
streamlit run app.py
```
Open your browser at `http://localhost:8501`.

---

## 🧪 Testing & Quality Assurance

Run the comprehensive unit test suite:
```bash
pytest tests/ -v
```
Tests cover:
- Data quality audits, duplicate row detection, negative financial anomaly checks.
- Sanitization pipeline, string trimming, categorical imputation.
- Executive KPI formulations, zero-division edge cases, delivered-order filtering.
- Statistical quintile RFM segmentation and bin-edge tie handling.
- Rule-based recommendation engine threshold triggers.

---

## 🛡️ Analytical Governance & Transparency

- **No Fabricated Profit:** Because merchant wholesale product costs (COGS) are not present in the public Olist dataset, metrics strictly denote Gross Merchandise Value (GMV), item prices, payment amounts, and freight fees.
- **Correlation vs. Causation:** Logistics delays correlate strongly with poor reviews, but are framed as diagnostic indicators rather than sole direct causes.

---

## 📄 License
This project is open-sourced under the MIT License.
