"""
BusinessPulse 360: Database Connection Manager
Provides SQLAlchemy engine creation, connection health checks,
and dual-mode routing (Live MySQL vs. Built-in Olist Demo).
"""

import os
from pathlib import Path
from typing import Dict, Any, Tuple, Optional
import pandas as pd
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

BASE_DIR = Path(__file__).resolve().parent.parent.parent
DATA_DIR = BASE_DIR / "data" / "olist"


class DatabaseManager:
    """
    Manages database connections, credentials, and dataset loaders.
    """

    def __init__(self):
        self.host = os.getenv("DB_HOST", "localhost")
        self.port = os.getenv("DB_PORT", "3306")
        self.db_name = os.getenv("DB_NAME", "businesspulse360")
        self.user = os.getenv("DB_USER", "root")
        self.password = os.getenv("DB_PASSWORD", "")
        self.app_mode = os.getenv("APP_MODE", "demo").lower()
        self._engine = None

    def get_connection_url(self) -> str:
        """Constructs safe SQLAlchemy MySQL connection string."""
        return f"mysql+pymysql://{self.user}:{self.password}@{self.host}:{self.port}/{self.db_name}"

    def test_mysql_connection(self) -> Tuple[bool, str]:
        """
        Tests whether the configured MySQL instance is reachable.
        Returns: (is_successful, message)
        """
        try:
            from sqlalchemy import create_engine, text
            engine = create_engine(self.get_connection_url(), connect_args={"connect_timeout": 3})
            with engine.connect() as conn:
                result = conn.execute(text("SELECT 1")).scalar()
                if result == 1:
                    return True, f"Successfully connected to MySQL at {self.host}:{self.port}/{self.db_name}"
            return False, "Failed to verify connection ping."
        except Exception as exc:
            return False, f"MySQL connection failed: {str(exc)}"

    def get_engine(self):
        """Returns or creates SQLAlchemy engine."""
        if self._engine is None:
            from sqlalchemy import create_engine
            self._engine = create_engine(
                self.get_connection_url(),
                pool_pre_ping=True,
                pool_size=5,
                max_overflow=10,
                pool_recycle=3600
            )
        return self._engine

    def load_demo_data(self) -> Dict[str, pd.DataFrame]:
        """
        Loads the bundled relational Olist dataset from CSV files.
        Ensures correct datetime parsing and data typing.
        """
        datasets = {}
        files = {
            "customers": "olist_customers_dataset.csv",
            "orders": "olist_orders_dataset.csv",
            "order_items": "olist_order_items_dataset.csv",
            "payments": "olist_order_payments_dataset.csv",
            "reviews": "olist_order_reviews_dataset.csv",
            "products": "olist_products_dataset.csv",
            "sellers": "olist_sellers_dataset.csv",
            "translations": "product_category_name_translation.csv"
        }

        for key, fname in files.items():
            fpath = DATA_DIR / fname
            if not fpath.exists():
                raise FileNotFoundError(f"Missing core demo dataset file: {fpath}")

            df = pd.read_csv(fpath)

            # Datetime parsing
            if key == "orders":
                date_cols = [
                    "order_purchase_timestamp", "order_approved_at",
                    "order_delivered_carrier_date", "order_delivered_customer_date",
                    "order_estimated_delivery_date"
                ]
                for col in date_cols:
                    if col in df.columns:
                        df[col] = pd.to_datetime(df[col], errors="coerce")

            elif key == "order_items":
                if "shipping_limit_date" in df.columns:
                    df["shipping_limit_date"] = pd.to_datetime(df["shipping_limit_date"], errors="coerce")
                for num_col in ["price", "freight_value"]:
                    if num_col in df.columns:
                        df[num_col] = pd.to_numeric(df[num_col], errors="coerce").fillna(0.0)

            elif key == "payments":
                if "payment_value" in df.columns:
                    df["payment_value"] = pd.to_numeric(df["payment_value"], errors="coerce").fillna(0.0)

            elif key == "reviews":
                date_cols = ["review_creation_date", "review_answer_timestamp"]
                for col in date_cols:
                    if col in df.columns:
                        df[col] = pd.to_datetime(df[col], errors="coerce")

            datasets[key] = df

        return datasets


# Global singleton helper
_db_manager_instance: Optional[DatabaseManager] = None


def get_db_manager() -> DatabaseManager:
    global _db_manager_instance
    if _db_manager_instance is None:
        _db_manager_instance = DatabaseManager()
    return _db_manager_instance
