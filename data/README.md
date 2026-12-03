# BusinessPulse 360 - Dataset Documentation & Data Dictionary

## 1. Primary Dataset: Brazilian E-Commerce Public Dataset by Olist
- **Source:** [Kaggle Brazilian E-Commerce by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)
- **Time Horizon:** 2017 to 2018
- **Context:** Real commercial orders placed at Olist Store marketplace in Brazil.
- **Relational Tables:**
  1. `olist_orders_dataset.csv`: Order header details, purchase timestamps, fulfillment lifecycle, and estimated vs. actual delivery dates.
  2. `olist_order_items_dataset.csv`: Line-item breakdown linking orders to products and sellers, with item pricing and freight charges.
  3. `olist_order_payments_dataset.csv`: Payment methods (credit card, boleto, voucher, debit card), installments, and total transaction values.
  4. `olist_customers_dataset.csv`: Customer IDs, unique customer identities (`customer_unique_id`), city, and Brazilian state.
  5. `olist_products_dataset.csv`: Physical dimensions, weights, and Portuguese product categories.
  6. `olist_sellers_dataset.csv`: Marketplace seller locations (city, state).
  7. `olist_order_reviews_dataset.csv`: 1 to 5 star ratings, feedback titles, and timestamps.
  8. `product_category_name_translation.csv`: Portuguese to English category mappings.

## 2. Metric Formulation & Business Rules
- **Revenue / GMV:** Sum of product item prices for completed (`delivered`) orders.
- **Total Payment Value:** Sum of actual tender processed through payment gateways.
- **Average Order Value (AOV):** `Total Revenue / Total Unique Delivered Orders`.
- **Repeat Customer Rate:** `Unique Customers with > 1 Order / Total Unique Customers * 100`.
- **On-Time Delivery Rate:** `Orders where delivered_date <= estimated_delivery_date / Total Delivered Orders * 100`.
- **Late Delivery Rate:** `Orders where delivered_date > estimated_delivery_date / Total Delivered Orders * 100`.
- **Important Disclosure:** As the Olist public dataset does not disclose Seller Cost of Goods Sold (COGS), BusinessPulse 360 strictly reports top-line Revenue, Gross Merchandise Value, and Freight Fees. It does not fabricate arbitrary margin/profit numbers.

## 3. Upload Templates (`data/templates/`)
- `sales_transactions_template.csv`: Single-table consolidated sales schema for SMBs.
- `orders_template.csv`: Order-level operational schema.
- `customers_template.csv`: Customer demographic schema.
- `products_template.csv`: Product catalog metadata schema.
