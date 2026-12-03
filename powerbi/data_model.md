# BusinessPulse 360: Power BI Dimensional Data Model Specification

## 1. Data Model Architecture (Star / Snowflake Schema)

To maximize Power BI VertiPaq engine compression and ensure optimal DAX evaluation speed, BusinessPulse 360 employs a multi-fact star schema.

```
                  +-------------------+
                  |     Dim_Date      |
                  +-------------------+
                     | (1)        | (1)
                     |            |
                     | (*)        | (*)
+-------------------+|         +-------------------+
|  Dim_Customers    |--------->|    Fact_Orders    |<---------+
+-------------------+ (1)  (*) +-------------------+ (*)     |
                                  | (1)                      |
                                  |                          |
                                  | (*)                      |
                               +-------------------+         |
                               | Fact_Order_Items  |         |
                               +-------------------+         |
                                  | (*)       | (*)          |
                                  |           |              |
                                  | (1)       | (1)          |
                     +-------------------+ +-------------------+
                     |   Dim_Products    | |    Dim_Sellers    |
                     +-------------------+ +-------------------+
                                  |
                                  | (*)
                                  v (1)
                     +-------------------------------+
                     | Dim_Product_Category_Translate |
                     +-------------------------------+
```

---

## 2. Table Specifications & Cardinalities

### Fact Tables
1. **`Fact_Orders`**
   - **Grain:** One row per individual customer order transaction.
   - **Keys:** `order_id` (PK), `customer_id` (FK), `order_purchase_timestamp` (FK to `Dim_Date`).
   - **Attributes:** `order_status`, `order_approved_at`, `order_delivered_carrier_date`, `order_delivered_customer_date`, `order_estimated_delivery_date`.

2. **`Fact_Order_Items`**
   - **Grain:** One row per line-item SKU inside an order.
   - **Keys:** `order_id` (FK to `Fact_Orders`), `order_item_id`, `product_id` (FK to `Dim_Products`), `seller_id` (FK to `Dim_Sellers`).
   - **Metrics:** `price` (Decimal), `freight_value` (Decimal).

3. **`Fact_Order_Payments`**
   - **Grain:** One row per payment tender sequence per order.
   - **Keys:** `order_id` (FK to `Fact_Orders`), `payment_sequential`.
   - **Metrics:** `payment_type`, `payment_installments`, `payment_value`.

4. **`Fact_Order_Reviews`**
   - **Grain:** One row per review survey per order.
   - **Keys:** `review_id` (PK), `order_id` (FK to `Fact_Orders`).
   - **Metrics:** `review_score` (1 to 5), `review_creation_date`.

---

### Dimension Tables
1. **`Dim_Customers`**
   - **Grain:** One row per customer transaction handle (`customer_id`), linking to `customer_unique_id`.
   - **Attributes:** `customer_city`, `customer_state`, `customer_zip_code_prefix`.

2. **`Dim_Products`**
   - **Grain:** One row per distinct product SKU (`product_id`).
   - **Attributes:** `product_category_name`, `product_category_name_english`, `product_weight_g`, `product_length_cm`, `product_height_cm`, `product_width_cm`.

3. **`Dim_Sellers`**
   - **Grain:** One row per marketplace merchant (`seller_id`).
   - **Attributes:** `seller_city`, `seller_state`, `seller_zip_code_prefix`.

4. **`Dim_Date` (Calendar Dimension)**
   - **Grain:** One row per calendar date spanning all transactions.
   - **DAX Table Definition:**
```dax
Dim_Date = 
VAR MinDate = DATE(2017, 1, 1)
VAR MaxDate = DATE(2018, 12, 31)
RETURN
    ADDCOLUMNS(
        CALENDAR(MinDate, MaxDate),
        "Year", YEAR([Date]),
        "YearMonth", FORMAT([Date], "YYYY-MM"),
        "MonthName", FORMAT([Date], "MMM"),
        "MonthNumber", MONTH([Date]),
        "Quarter", "Q" & FORMAT([Date], "Q"),
        "DayOfWeek", FORMAT([Date], "ddd"),
        "DayOfWeekNumber", WEEKDAY([Date], 2),
        "IsWeekend", IF(WEEKDAY([Date], 2) >= 6, "Weekend", "Weekday")
    )
```

---

## 3. Relationships & Relationship Settings
| From (Fact) | To (Dimension) | From Column | To Column | Cardinality | Cross Filter | Active |
|-------------|----------------|-------------|-----------|-------------|--------------|--------|
| `Fact_Orders` | `Dim_Customers` | `customer_id` | `customer_id` | Many-to-One (*:1) | Single (`Dim` filters `Fact`) | Yes |
| `Fact_Orders` | `Dim_Date` | `order_purchase_timestamp` (Date) | `Date` | Many-to-One (*:1) | Single | Yes |
| `Fact_Order_Items` | `Fact_Orders` | `order_id` | `order_id` | Many-to-One (*:1) | Single | Yes |
| `Fact_Order_Items` | `Dim_Products` | `product_id` | `product_id` | Many-to-One (*:1) | Single | Yes |
| `Fact_Order_Items` | `Dim_Sellers` | `seller_id` | `seller_id` | Many-to-One (*:1) | Single | Yes |
| `Fact_Order_Payments` | `Fact_Orders` | `order_id` | `order_id` | Many-to-One (*:1) | Single | Yes |
| `Fact_Order_Reviews` | `Fact_Orders` | `order_id` | `order_id` | Many-to-One (*:1) | Single | Yes |
