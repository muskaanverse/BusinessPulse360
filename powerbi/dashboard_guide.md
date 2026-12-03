# BusinessPulse 360: Power BI Companion Dashboard Build Guide

## 1. Overview & Setup Instructions

This guide provides end-to-end instructions for assembling the 5-page BusinessPulse 360 companion Power BI report using Power BI Desktop.

### Step 1: Connect to Cleaned Business Data
1. Launch **Power BI Desktop**.
2. Select **Get Data** -> **Folder** (point to `data/olist/`) OR select **MySQL Database** (enter `localhost:3306`, database `businesspulse360`).
3. Load the 8 relational tables:
   - `olist_orders_dataset.csv` -> rename to `Fact_Orders`
   - `olist_order_items_dataset.csv` -> rename to `Fact_Order_Items`
   - `olist_order_payments_dataset.csv` -> rename to `Fact_Order_Payments`
   - `olist_order_reviews_dataset.csv` -> rename to `Fact_Order_Reviews`
   - `olist_customers_dataset.csv` -> rename to `Dim_Customers`
   - `olist_products_dataset.csv` -> rename to `Dim_Products`
   - `olist_sellers_dataset.csv` -> rename to `Dim_Sellers`
   - `product_category_name_translation.csv` -> merge into `Dim_Products` to populate `category_name_english`.
4. Create the `Dim_Date` table using the DAX script in `powerbi/data_model.md`.
5. Establish relationships as defined in `powerbi/data_model.md`.
6. Create a dedicated **_Measures** table to house the DAX formulas from `powerbi/dax_measures.md`.

---

## 2. Page-by-Page Dashboard Wireframes & Layouts

### PAGE 1: Executive Overview
- **Header Banner:** Title "BusinessPulse 360 — Executive Business Overview", company logo, last refresh date.
- **Top Slicers:** Date Range Slider (`Dim_Date[Date]`), Customer State Dropdown (`Dim_Customers[customer_state]`).
- **Row 1 (KPI Cards):**
  - Card 1: `[Total Sales]` (Formatted as Currency `$`)
  - Card 2: `[Total Delivered Orders]` (Integer)
  - Card 3: `[Average Order Value]` (Currency `$`)
  - Card 4: `[Repeat Customer Rate Pct]` (Percentage `%`)
  - Card 5: `[On Time Delivery Rate Pct]` (Percentage `%`)
- **Row 2 (Visuals):**
  - Left Visual: **Line & Clustered Column Chart**
    - Shared Axis: `Dim_Date[YearMonth]`
    - Column Values: `[Total Sales]`
    - Line Values: `[MoM Sales Growth Pct]`
  - Right Visual: **Donut Chart**
    - Legend: `Fact_Order_Payments[payment_type]`
    - Values: `[Total Sales]`
- **Row 3 (Visuals):**
  - Left Visual: **Horizontal Bar Chart** (Top 8 Categories)
    - Y-Axis: `Dim_Products[product_category_name_english]`
    - X-Axis: `[Total Sales]`
  - Right Visual: **Filled Map / Shape Map** (Brazil States)
    - Location: `Dim_Customers[customer_state]`
    - Color Saturation: `[Total Sales]`

---

### PAGE 2: Sales Intelligence
- **Top Slicers:** Year, Category Multiselect, Payment Method.
- **Visual 1 (Area / Ribbon Chart):**
  - X-Axis: `Dim_Date[Date]`
  - Y-Axis: `[Total Sales]` and `[Sales 30D Moving Avg]` (Overlay to showcase rolling trend)
- **Visual 2 (Decomposition Tree):**
  - Analyze: `[Total Sales]`
  - Explain By: `Dim_Products[category_name_english]` -> `Dim_Customers[customer_state]` -> `Fact_Order_Payments[payment_type]`
- **Visual 3 (Matrix Grid):**
  - Rows: `Dim_Date[Year]` and `Dim_Date[MonthName]`
  - Values: `[Total Sales]`, `[Sales Previous Month]`, `[MoM Sales Growth Pct]`, `[Total Delivered Orders]`, `[Average Order Value]`
  - Conditional Formatting: Color green for positive MoM growth, red for negative.

---

### PAGE 3: Customer 360 & RFM Segmentation
- **Top Slicers:** RFM Segment Dropdown, State, Date Horizon.
- **Row 1 (KPI Cards):**
  - `[Total Unique Customers]`, `[Repeat Buyers Count]`, `[Repeat Customer Rate Pct]`, `[Average CLV]`
- **Visual 1 (Treemap):**
  - Group: `RFM_Segment`
  - Values: `[Customer Monetary]`
  - Tooltips: `[Total Unique Customers]`, `[Average CLV]`
- **Visual 2 (Scatter Chart — Recency vs Monetary):**
  - X-Axis: `[Customer Recency Days]` (Reversed: low days to right)
  - Y-Axis: `[Customer Monetary]`
  - Size: `[Customer Frequency]`
  - Legend: `RFM_Segment`
- **Visual 3 (Table — Customer Lookup with Drill-Through):**
  - Columns: `customer_unique_id`, `customer_state`, `RFM_Segment`, `Recency Days`, `Orders`, `Spend`

---

### PAGE 4: Product & Seller Intelligence
- **Top Slicers:** Category Slicer, Seller State Slicer.
- **Visual 1 (Line & Clustered Column — Pareto Analysis):**
  - Shared Axis: `Dim_Products[category_name_english]`
  - Column Values: `[Total Sales]` (Sorted Descending)
  - Line Values: `[Category Cumulative Share Pct]`
  - Constant Line: Horizontal reference line at 80% (Pareto cutoff)
- **Visual 2 (Scatter Plot — Seller Risk Matrix):**
  - X-Axis: `[Avg Delivery Days]`
  - Y-Axis: `[Average Review Score]`
  - Size: `[Total Sales]`
  - Details: `Dim_Sellers[seller_id]`
  - Quadrant Lines: Reference lines at Average Rating = 3.8 and Delivery Days = 14. Top-left quadrant represents elite sellers; bottom-right represents operational liabilities.

---

### PAGE 5: Delivery & Operational Logistics
- **Top Slicers:** Delivery Status Slicer, Destination State Slicer.
- **Row 1 (KPI Cards):**
  - `[On Time Delivery Rate Pct]`, `[Late Delivery Rate Pct]`, `[Avg Delivery Days]`
- **Visual 1 (Funnel Chart):**
  - Category: `Fact_Orders[order_status]`
  - Values: `[Total Orders Placed]`
- **Visual 2 (Clustered Bar Chart — State Delivery SLAs):**
  - Y-Axis: `Dim_Customers[customer_state]` (Top 15 states)
  - Values: `[Avg Delivery Days]`
  - Color Saturation: `[Late Delivery Rate Pct]`
- **Visual 3 (100% Stacked Bar Chart — Review Impact):**
  - Y-Axis: Delay Tiers (`>5 Days Early`, `On Time`, `1-3 Days Late`, `4-7 Days Late`, `>7 Days Late`)
  - X-Axis: % of Total Reviews by Star Rating (1 Star to 5 Stars)
  - Highlights the collapse of 5-star ratings when deliveries run late.
