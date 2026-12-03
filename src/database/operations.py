"""
BusinessPulse 360: Database & Analytical Query Operations
Executes relational operations and produces joined master analytics frames.
"""

from typing import Dict, Any, Optional
import pandas as pd
from .connection import get_db_manager


def load_all_data(force_demo: bool = False) -> Dict[str, pd.DataFrame]:
    """
    Loads business data either from live MySQL (if connected and not force_demo)
    or from the built-in Olist demo repository.
    """
    db = get_db_manager()

    if not force_demo and db.app_mode == "mysql":
        is_conn, msg = db.test_mysql_connection()
        if is_conn:
            engine = db.get_engine()
            table_map = {
                "customers": "SELECT * FROM customers",
                "orders": "SELECT * FROM orders",
                "order_items": "SELECT * FROM order_items",
                "payments": "SELECT * FROM order_payments",
                "reviews": "SELECT * FROM order_reviews",
                "products": "SELECT * FROM products",
                "sellers": "SELECT * FROM sellers",
                "translations": "SELECT * FROM product_category_translation"
            }
            datasets = {}
            for key, query in table_map.items():
                datasets[key] = pd.read_sql(query, con=engine)
            return datasets

    # Fallback / Default: Built-in Olist demo dataset
    return db.load_demo_data()


def build_unified_orders_df(datasets: Dict[str, pd.DataFrame]) -> pd.DataFrame:
    """
    Creates an aggregated, enriched analytical order-level dataset.
    Joins orders, customers, items, payments, reviews, and categories.
    """
    orders = datasets["orders"].copy()
    items = datasets["order_items"].copy()
    payments = datasets["payments"].copy()
    reviews = datasets["reviews"].copy()
    customers = datasets["customers"].copy()
    products = datasets["products"].copy()
    translations = datasets["translations"].copy()

    # Aggregate items to order level
    items_agg = items.groupby("order_id").agg(
        total_items=("order_item_id", "count"),
        total_price=("price", "sum"),
        total_freight=("freight_value", "sum"),
        primary_product_id=("product_id", "first"),
        seller_id=("seller_id", "first")
    ).reset_index()

    # Merge product category translations
    products_enriched = products.merge(
        translations,
        on="product_category_name",
        how="left"
    )
    products_enriched["category_name"] = products_enriched[
        "product_category_name_english"
    ].fillna(products_enriched["product_category_name"]).fillna("other")

    # Guard against duplicate product_id rows in catalog
    products_unique = products_enriched.drop_duplicates(subset=["product_id"])[["product_id", "category_name"]]

    items_agg = items_agg.merge(
        products_unique,
        left_on="primary_product_id",
        right_on="product_id",
        how="left"
    )

    # Aggregate payments to order level
    payments_agg = payments.groupby("order_id").agg(
        payment_type=("payment_type", "first"),
        payment_installments=("payment_installments", "max"),
        total_payment_value=("payment_value", "sum")
    ).reset_index()

    # Aggregate reviews to order level
    reviews_agg = reviews.groupby("order_id").agg(
        review_score=("review_score", "mean")
    ).reset_index()

    # Master Join
    df = orders.merge(customers, on="customer_id", how="left")
    df = df.merge(items_agg, on="order_id", how="left")
    df = df.merge(payments_agg, on="order_id", how="left")
    df = df.merge(reviews_agg, on="order_id", how="left")

    # Clean missing values
    df["total_price"] = df["total_price"].fillna(0.0)
    df["total_freight"] = df["total_freight"].fillna(0.0)
    df["total_order_value"] = df["total_price"] + df["total_freight"]
    df["category_name"] = df["category_name"].fillna("other")

    # Delivery duration metrics
    df["delivery_duration_days"] = (
        df["order_delivered_customer_date"] - df["order_purchase_timestamp"]
    ).dt.total_seconds() / 86400.0

    df["estimated_duration_days"] = (
        df["order_estimated_delivery_date"] - df["order_purchase_timestamp"]
    ).dt.total_seconds() / 86400.0

    df["delay_days"] = (
        df["order_delivered_customer_date"] - df["order_estimated_delivery_date"]
    ).dt.total_seconds() / 86400.0

    df["is_delivered"] = df["order_status"] == "delivered"
    df["is_late"] = df["delay_days"] > 0

    return df


def run_custom_query(sql_query: str) -> pd.DataFrame:
    """Executes a custom raw SQL query against the active MySQL engine."""
    db = get_db_manager()
    is_conn, msg = db.test_mysql_connection()
    if not is_conn:
        raise ConnectionError(f"MySQL not available: {msg}")
    engine = db.get_engine()
    return pd.read_sql(sql_query, con=engine)
