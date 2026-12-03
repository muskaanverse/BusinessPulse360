# BusinessPulse 360: Power BI DAX Measures Library
## Companion Data Analysis Expressions for Enterprise Reporting

This document details over 25 verified DAX measures implemented in the BusinessPulse 360 companion Power BI model. All measures follow strict business definitions and adhere to DAX best practices (`DIVIDE` with alternate results, time intelligence, and windowing).

---

## 1. Executive & Core Sales Measures

### Measure 1: Total Sales (Gross Merchandise Value)
```dax
Total Sales = 
CALCULATE(
    SUM('Fact_Order_Items'[price]),
    'Fact_Orders'[order_status] = "delivered"
)
```
*Business Purpose:* Sums individual line-item merchandise prices strictly for delivered customer orders, avoiding revenue distortion from canceled transactions.

---

### Measure 2: Total Delivered Orders
```dax
Total Delivered Orders = 
CALCULATE(
    DISTINCTCOUNT('Fact_Orders'[order_id]),
    'Fact_Orders'[order_status] = "delivered"
)
```

---

### Measure 3: Total Orders Placed (All Lifecycles)
```dax
Total Orders Placed = 
DISTINCTCOUNT('Fact_Orders'[order_id])
```

---

### Measure 4: Average Order Value (AOV)
```dax
Average Order Value = 
DIVIDE([Total Sales], [Total Delivered Orders], 0.00)
```
*Business Purpose:* Computes the average spend per completed order. Uses safe `DIVIDE` to prevent divide-by-zero errors.

---

### Measure 5: Total Freight Value
```dax
Total Freight = 
CALCULATE(
    SUM('Fact_Order_Items'[freight_value]),
    'Fact_Orders'[order_status] = "delivered"
)
```

---

### Measure 6: Freight-to-Merchandise Ratio (%)
```dax
Freight Ratio Pct = 
DIVIDE([Total Freight], [Total Sales], 0.00) * 100
```
*Business Purpose:* Measures shipping friction relative to order value. Benchmarked against a 25% threshold.

---

## 2. Customer Retention & Repeat Behavior

### Measure 7: Total Unique Customers
```dax
Total Unique Customers = 
DISTINCTCOUNT('Dim_Customers'[customer_unique_id])
```

---

### Measure 8: Repeat Buyers Count
```dax
Repeat Buyers Count = 
COUNTROWS(
    FILTER(
        VALUES('Dim_Customers'[customer_unique_id]),
        CALCULATE(DISTINCTCOUNT('Fact_Orders'[order_id]), 'Fact_Orders'[order_status] = "delivered") > 1
    )
)
```

---

### Measure 9: Repeat Customer Rate (%)
```dax
Repeat Customer Rate Pct = 
DIVIDE([Repeat Buyers Count], [Total Unique Customers], 0.00) * 100
```
*Business Purpose:* Core retention KPI quantifying the share of the active customer base that has completed repeat purchases.

---

### Measure 10: Average Customer Lifetime Value (CLV)
```dax
Average CLV = 
DIVIDE([Total Sales], [Total Unique Customers], 0.00)
```

---

## 3. Time Intelligence & Growth Calculations

### Measure 11: Previous Month Sales (MoM)
```dax
Sales Previous Month = 
CALCULATE(
    [Total Sales],
    PREVIOUSMONTH('Dim_Date'[Date])
)
```

---

### Measure 12: Month-over-Month (MoM) Sales Growth (%)
```dax
MoM Sales Growth Pct = 
VAR CurrentSales = [Total Sales]
VAR PriorSales = [Sales Previous Month]
RETURN
    IF(
        ISBLANK(PriorSales) || PriorSales = 0,
        BLANK(),
        DIVIDE(CurrentSales - PriorSales, PriorSales, 0.00) * 100
    )
```

---

### Measure 13: Same Period Last Year Sales (YoY)
```dax
Sales SPLY = 
CALCULATE(
    [Total Sales],
    SAMEPERIODLASTYEAR('Dim_Date'[Date])
)
```

---

### Measure 14: Year-over-Year (YoY) Sales Growth (%)
```dax
YoY Sales Growth Pct = 
VAR CurrentSales = [Total Sales]
VAR PriorYearSales = [Sales SPLY]
RETURN
    IF(
        ISBLANK(PriorYearSales) || PriorYearSales = 0,
        BLANK(),
        DIVIDE(CurrentSales - PriorYearSales, PriorYearSales, 0.00) * 100
    )
```

---

### Measure 15: Cumulative Running Total Sales (YTD)
```dax
Cumulative Sales YTD = 
TOTALYTD([Total Sales], 'Dim_Date'[Date])
```

---

### Measure 16: 30-Day Rolling Moving Average Sales
```dax
Sales 30D Moving Avg = 
AVERAGEX(
    DATESINPERIOD('Dim_Date'[Date], LASTDATE('Dim_Date'[Date]), -30, DAY),
    [Total Sales]
)
```
*Business Purpose:* Smooths seasonal transaction spikes and exposes underlying structural demand.

---

## 4. Delivery & Operational Logistics

### Measure 17: Average Delivery Days
```dax
Avg Delivery Days = 
AVERAGEX(
    FILTER('Fact_Orders', 'Fact_Orders'[order_status] = "delivered" && NOT(ISBLANK('Fact_Orders'[order_delivered_customer_date]))),
    DATEDIFF('Fact_Orders'[order_purchase_timestamp], 'Fact_Orders'[order_delivered_customer_date], DAY)
)
```

---

### Measure 18: On-Time Delivered Orders Count
```dax
On Time Orders Count = 
CALCULATE(
    DISTINCTCOUNT('Fact_Orders'[order_id]),
    'Fact_Orders'[order_status] = "delivered",
    'Fact_Orders'[order_delivered_customer_date] <= 'Fact_Orders'[order_estimated_delivery_date]
)
```

---

### Measure 19: On-Time Delivery Rate (%)
```dax
On Time Delivery Rate Pct = 
DIVIDE([On Time Orders Count], [Total Delivered Orders], 0.00) * 100
```

---

### Measure 20: Late Deliveries Count
```dax
Late Deliveries Count = 
CALCULATE(
    DISTINCTCOUNT('Fact_Orders'[order_id]),
    'Fact_Orders'[order_status] = "delivered",
    'Fact_Orders'[order_delivered_customer_date] > 'Fact_Orders'[order_estimated_delivery_date]
)
```

---

### Measure 21: Late Delivery Rate (%)
```dax
Late Delivery Rate Pct = 
DIVIDE([Late Deliveries Count], [Total Delivered Orders], 0.00) * 100
```

---

### Measure 22: Average Customer Review Rating
```dax
Average Review Score = 
AVERAGE('Fact_Order_Reviews'[review_score])
```

---

## 5. RFM Scoring & Advanced DAX

### Measure 23: Customer Recency (Days)
```dax
Customer Recency Days = 
VAR MaxDate = CALCULATE(MAX('Fact_Orders'[order_purchase_timestamp]), ALL('Fact_Orders'))
VAR CustLastPurchase = MAX('Fact_Orders'[order_purchase_timestamp])
RETURN
    DATEDIFF(CustLastPurchase, MaxDate, DAY)
```

---

### Measure 24: Customer Frequency
```dax
Customer Frequency = 
CALCULATE(
    DISTINCTCOUNT('Fact_Orders'[order_id]),
    'Fact_Orders'[order_status] = "delivered"
)
```

---

### Measure 25: Customer Monetary Total
```dax
Customer Monetary = 
CALCULATE(
    SUM('Fact_Order_Items'[price]),
    'Fact_Orders'[order_status] = "delivered"
)
```

---

### Measure 26: Category Cumulative Share Pct (Pareto)
```dax
Category Cumulative Share Pct = 
VAR TotalCatSales = CALCULATE([Total Sales], ALLSELECTED('Dim_Products'[category_name]))
VAR CurrentSales = [Total Sales]
VAR CumulativeSales = 
    CALCULATE(
        [Total Sales],
        FILTER(
            ALLSELECTED('Dim_Products'[category_name]),
            [Total Sales] >= CurrentSales
        )
    )
RETURN
    DIVIDE(CumulativeSales, TotalCatSales, 0.00) * 100
```
*Business Purpose:* Computes the Pareto 80/20 curve dynamically inside Power BI visuals.
