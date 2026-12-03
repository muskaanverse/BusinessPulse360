"""
BusinessPulse 360: Schema Mapping Engine
Maps arbitrary user-uploaded CSV/Excel column names to standardized business schemas.
"""

from typing import Dict, List, Optional, Tuple, Any
import re

TEMPLATE_SCHEMAS: Dict[str, Dict[str, Any]] = {
    "sales_transactions": {
        "name": "Sales Transactions (Consolidated)",
        "description": "Single-table transaction log including order, customer, price, and status.",
        "required_fields": ["order_id", "order_date", "total_price"],
        "optional_fields": ["customer_id", "product_id", "category_name", "freight_value", "payment_type", "customer_state", "status"],
        "field_synonyms": {
            "order_id": ["order_id", "order_number", "invoice_no", "invoice_id", "order_no", "transaction_id"],
            "order_date": ["order_date", "transaction_date", "purchase_date", "order_purchase_timestamp", "date", "created_at"],
            "total_price": ["total_price", "price", "unit_price", "amount", "order_value", "sales", "revenue", "item_price"],
            "customer_id": ["customer_id", "customer_unique_id", "client_id", "user_id", "customer_code"],
            "product_id": ["product_id", "item_id", "sku", "product_code"],
            "category_name": ["category_name", "category", "product_category", "product_category_name_english", "department"],
            "freight_value": ["freight_value", "freight", "shipping", "shipping_cost", "freight_cost"],
            "payment_type": ["payment_type", "payment_method", "tender_type"],
            "customer_state": ["customer_state", "state", "region", "province"],
            "status": ["status", "order_status", "delivery_status"]
        }
    },
    "orders": {
        "name": "Orders Master",
        "description": "Order header records with timestamps, customer ID, and fulfillment status.",
        "required_fields": ["order_id", "order_purchase_timestamp", "order_status"],
        "optional_fields": ["customer_id", "order_delivered_customer_date", "order_estimated_delivery_date"],
        "field_synonyms": {
            "order_id": ["order_id", "order_number", "id"],
            "order_purchase_timestamp": ["order_purchase_timestamp", "order_date", "purchase_time", "purchase_date", "created_at"],
            "order_status": ["order_status", "status", "state"],
            "customer_id": ["customer_id", "customer_unique_id", "client_id"],
            "order_delivered_customer_date": ["order_delivered_customer_date", "delivered_date", "delivery_date", "actual_delivery"],
            "order_estimated_delivery_date": ["order_estimated_delivery_date", "estimated_delivery_date", "est_delivery", "estimated_date"]
        }
    },
    "customers": {
        "name": "Customers Master",
        "description": "Customer demographic details and unique identity keys.",
        "required_fields": ["customer_id"],
        "optional_fields": ["customer_unique_id", "customer_city", "customer_state", "customer_zip_code_prefix"],
        "field_synonyms": {
            "customer_id": ["customer_id", "client_id", "user_id"],
            "customer_unique_id": ["customer_unique_id", "unique_id", "person_id"],
            "customer_city": ["customer_city", "city", "town"],
            "customer_state": ["customer_state", "state", "province"],
            "customer_zip_code_prefix": ["customer_zip_code_prefix", "zip", "zip_code", "postal_code", "pincode"]
        }
    },
    "products": {
        "name": "Products Catalog",
        "description": "Product dimensions, weight, and category classification.",
        "required_fields": ["product_id"],
        "optional_fields": ["product_category_name", "product_weight_g", "product_length_cm", "product_height_cm", "product_width_cm"],
        "field_synonyms": {
            "product_id": ["product_id", "sku", "item_code"],
            "product_category_name": ["product_category_name", "category", "product_category"],
            "product_weight_g": ["product_weight_g", "weight", "weight_g"],
            "product_length_cm": ["product_length_cm", "length"],
            "product_height_cm": ["product_height_cm", "height"],
            "product_width_cm": ["product_width_cm", "width"]
        }
    }
}


class SchemaMapper:
    """
    Infers optimal mapping between user uploaded column names and canonical template schemas.
    """

    @staticmethod
    def infer_template(uploaded_columns: List[str]) -> str:
        """
        Determines the best-fitting template based on column overlap.
        """
        best_template = "sales_transactions"
        highest_score = -1

        normalized_cols = [c.lower().strip() for c in uploaded_columns]

        for template_key, schema in TEMPLATE_SCHEMAS.items():
            score = 0
            all_fields = schema["required_fields"] + schema["optional_fields"]
            synonyms = schema["field_synonyms"]

            for field_name in all_fields:
                possible_names = synonyms.get(field_name, [field_name])
                if any(syn in normalized_cols for syn in possible_names):
                    # Higher weight for required fields
                    score += 3 if field_name in schema["required_fields"] else 1

            if score > highest_score:
                highest_score = score
                best_template = template_key

        return best_template

    @staticmethod
    def suggest_mappings(template_key: str, uploaded_columns: List[str]) -> Dict[str, Optional[str]]:
        """
        Suggests mapping: canonical_field -> uploaded_column_name (or None)
        """
        schema = TEMPLATE_SCHEMAS.get(template_key, TEMPLATE_SCHEMAS["sales_transactions"])
        all_fields = schema["required_fields"] + schema["optional_fields"]
        synonyms = schema["field_synonyms"]

        mappings: Dict[str, Optional[str]] = {}
        used_cols = set()

        for field_name in all_fields:
            candidate_synonyms = synonyms.get(field_name, [field_name])
            matched_col = None

            # 1. Exact match
            for col in uploaded_columns:
                norm_col = col.lower().strip()
                if norm_col in candidate_synonyms and col not in used_cols:
                    matched_col = col
                    break

            # 2. Fuzzy substring match if not found
            if not matched_col:
                for col in uploaded_columns:
                    norm_col = col.lower().strip()
                    if col not in used_cols:
                        for syn in candidate_synonyms:
                            if syn in norm_col or norm_col in syn:
                                matched_col = col
                                break
                    if matched_col:
                        break

            mappings[field_name] = matched_col
            if matched_col:
                used_cols.add(matched_col)

        return mappings
