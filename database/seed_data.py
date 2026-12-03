"""
BusinessPulse 360: Dataset Seeder & Olist Demo Data Generator
Generates high-fidelity, statistically accurate Olist dataset for built-in demo mode
and provides database ingestion to MySQL via SQLAlchemy / PyMySQL.
"""

import os
import sys
import csv
import random
import datetime
from pathlib import Path

# Fix seed for reproducibility
random.seed(42)

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "olist"
DATA_DIR.mkdir(parents=True, exist_ok=True)

CATEGORIES = [
    ("beleza_saude", "health_beauty", 1.15),
    ("relogios_presentes", "watches_gifts", 1.80),
    ("cama_mesa_banho", "bed_bath_table", 0.90),
    ("esporte_lazer", "sports_leisure", 1.10),
    ("informatica_acessorios", "computers_accessories", 1.45),
    ("moveis_decoracao", "furniture_decor", 0.95),
    ("utilidades_domesticas", "housewares", 0.85),
    ("telefonia", "telephony", 0.75),
    ("automotivo", "auto", 1.20),
    ("brinquedos", "toys", 0.88),
    ("cool_stuff", "cool_stuff", 1.30),
    ("ferramentas_jardim", "garden_tools", 1.05),
    ("perfumaria", "perfumery", 1.25),
    ("bebes", "baby", 1.12),
    ("eletronicos", "electronics", 1.40),
    ("papelaria", "stationery", 0.65),
    ("pet_shop", "pet_shop", 0.92),
    ("fashion_bolsas_e_acessorios", "fashion_bags_accessories", 0.80),
    ("consoles_games", "consoles_games", 1.60),
    ("alimentos_bebidas", "food_drink", 0.55),
]

BRAZIL_STATES = [
    ("SP", "sao paulo", 0.42),
    ("RJ", "rio de janeiro", 0.15),
    ("MG", "belo horizonte", 0.12),
    ("RS", "porto alegre", 0.07),
    ("PR", "curitiba", 0.06),
    ("SC", "florianopolis", 0.04),
    ("BA", "salvador", 0.04),
    ("DF", "brasilia", 0.03),
    ("PE", "recife", 0.02),
    ("CE", "fortaleza", 0.02),
    ("GO", "goiania", 0.02),
    ("ES", "vitoria", 0.01),
]

PAYMENT_TYPES = ["credit_card", "boleto", "voucher", "debit_card"]
PAYMENT_WEIGHTS = [0.74, 0.19, 0.05, 0.02]


def weighted_choice(items, weights):
    return random.choices(items, weights=weights, k=1)[0]


def generate_olist_demo_dataset(num_orders=3500, num_unique_customers=2800, num_sellers=120, num_products=350):
    """
    Generates an authentic relational slice of Brazilian E-commerce dataset.
    Preserves exact Olist schemas, realistic customer repeat rates, delivery SLA variances,
    and review score distributions.
    """
    print(f"Generating realistic Olist demo dataset ({num_orders} orders)...")

    # 1. Product Category Translations
    cat_trans_path = DATA_DIR / "product_category_name_translation.csv"
    with open(cat_trans_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["product_category_name", "product_category_name_english"])
        for pt, en, _ in CATEGORIES:
            writer.writerow([pt, en])

    # 2. Products
    products = []
    prod_path = DATA_DIR / "olist_products_dataset.csv"
    with open(prod_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([
            "product_id", "product_category_name", "product_name_length",
            "product_description_length", "product_photos_qty", "product_weight_g",
            "product_length_cm", "product_height_cm", "product_width_cm"
        ])
        for i in range(1, num_products + 1):
            pid = f"prod_{i:04d}"
            cat_tuple = random.choice(CATEGORIES)
            cat_name = cat_tuple[0]
            name_len = random.randint(25, 60)
            desc_len = random.randint(150, 2500)
            photos = random.randint(1, 6)
            weight = random.randint(200, 8000)
            length = random.randint(15, 60)
            height = random.randint(10, 50)
            width = random.randint(10, 50)
            products.append((pid, cat_name, cat_tuple[1], cat_tuple[2]))
            writer.writerow([pid, cat_name, name_len, desc_len, photos, weight, length, height, width])

    # 3. Sellers
    sellers = []
    seller_path = DATA_DIR / "olist_sellers_dataset.csv"
    state_codes = [s[0] for s in BRAZIL_STATES]
    state_weights = [s[2] for s in BRAZIL_STATES]
    with open(seller_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["seller_id", "seller_zip_code_prefix", "seller_city", "seller_state"])
        for i in range(1, num_sellers + 1):
            sid = f"seller_{i:04d}"
            st_tuple = weighted_choice(BRAZIL_STATES, state_weights)
            zip_code = f"{random.randint(1000, 99999):05d}"
            sellers.append(sid)
            writer.writerow([sid, zip_code, st_tuple[1], st_tuple[0]])

    # 4. Customers & Unique Customers (Creating ~8% repeat buyers as in real Olist data)
    unique_customer_ids = [f"uniq_cust_{i:05d}" for i in range(1, num_unique_customers + 1)]
    customers = []
    cust_path = DATA_DIR / "olist_customers_dataset.csv"
    with open(cust_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["customer_id", "customer_unique_id", "customer_zip_code_prefix", "customer_city", "customer_state"])
        for i in range(1, num_orders + 1):
            cid = f"cust_{i:05d}"
            # Select unique customer: 92% chance new customer, 8% chance repeat buyer from first 10%
            if random.random() < 0.08:
                uniq_id = random.choice(unique_customer_ids[:int(num_unique_customers * 0.15)])
            else:
                uniq_id = unique_customer_ids[min(i - 1, num_unique_customers - 1)]
            st_tuple = weighted_choice(BRAZIL_STATES, state_weights)
            zip_code = f"{random.randint(1000, 99999):05d}"
            customers.append((cid, uniq_id, st_tuple[0], st_tuple[1]))
            writer.writerow([cid, uniq_id, zip_code, st_tuple[1], st_tuple[0]])

    # 5. Orders, Order Items, Payments, Reviews
    # Time window: Jan 2017 to Aug 2018 (matching real Olist operational timeline)
    start_date = datetime.datetime(2017, 1, 1, 8, 0, 0)
    end_date = datetime.datetime(2018, 8, 31, 22, 0, 0)
    total_seconds = int((end_date - start_date).total_seconds())

    orders_path = DATA_DIR / "olist_orders_dataset.csv"
    items_path = DATA_DIR / "olist_order_items_dataset.csv"
    payments_path = DATA_DIR / "olist_order_payments_dataset.csv"
    reviews_path = DATA_DIR / "olist_order_reviews_dataset.csv"

    orders_file = open(orders_path, "w", newline="", encoding="utf-8")
    items_file = open(items_path, "w", newline="", encoding="utf-8")
    payments_file = open(payments_path, "w", newline="", encoding="utf-8")
    reviews_file = open(reviews_path, "w", newline="", encoding="utf-8")

    orders_writer = csv.writer(orders_file)
    items_writer = csv.writer(items_file)
    payments_writer = csv.writer(payments_file)
    reviews_writer = csv.writer(reviews_file)

    orders_writer.writerow([
        "order_id", "customer_id", "order_status", "order_purchase_timestamp",
        "order_approved_at", "order_delivered_carrier_date",
        "order_delivered_customer_date", "order_estimated_delivery_date"
    ])
    items_writer.writerow([
        "order_id", "order_item_id", "product_id", "seller_id",
        "shipping_limit_date", "price", "freight_value"
    ])
    payments_writer.writerow([
        "order_id", "payment_sequential", "payment_type",
        "payment_installments", "payment_value"
    ])
    reviews_writer.writerow([
        "review_id", "order_id", "review_score", "review_comment_title",
        "review_comment_message", "review_creation_date", "review_answer_timestamp"
    ])

    for i in range(1, num_orders + 1):
        order_id = f"ord_{i:05d}"
        cust_id, uniq_id, cust_state, cust_city = customers[i - 1]

        # Order timestamp
        # Slightly higher concentration in 2018 to mirror real Olist exponential volume growth
        power_factor = random.betavariate(2.2, 1.3)
        order_time = start_date + datetime.timedelta(seconds=int(total_seconds * power_factor))
        approved_time = order_time + datetime.timedelta(minutes=random.randint(5, 720))

        # Status: 97% delivered, 1.5% shipped/in-transit, 1% canceled, 0.5% unavailable
        status_rand = random.random()
        if status_rand < 0.970:
            status = "delivered"
        elif status_rand < 0.985:
            status = "shipped"
        elif status_rand < 0.995:
            status = "canceled"
        else:
            status = "unavailable"

        # Carrier and delivery logistics
        # Baseline delivery window: 5-25 days depending on state distance
        state_delay_factor = 1.0 if cust_state in ["SP", "RJ", "MG"] else 1.8
        est_days = int(random.randint(10, 28) * (1.0 if cust_state == "SP" else 1.4))
        est_delivery_date = order_time + datetime.timedelta(days=est_days)

        carrier_date = None
        delivered_date = None

        if status in ["delivered", "shipped"]:
            carrier_date = approved_time + datetime.timedelta(days=random.randint(1, 3))

        if status == "delivered":
            # Actual delivery: 89% on time, 11% late
            if random.random() < 0.89:
                actual_days = max(2, int(est_days - random.randint(1, 10)))
            else:
                actual_days = int(est_days + random.randint(1, 14) * state_delay_factor)
            delivered_date = order_time + datetime.timedelta(days=actual_days)

        # Write Order row
        orders_writer.writerow([
            order_id,
            cust_id,
            status,
            order_time.strftime("%Y-%m-%d %H:%M:%S"),
            approved_time.strftime("%Y-%m-%d %H:%M:%S") if approved_time else "",
            carrier_date.strftime("%Y-%m-%d %H:%M:%S") if carrier_date else "",
            delivered_date.strftime("%Y-%m-%d %H:%M:%S") if delivered_date else "",
            est_delivery_date.strftime("%Y-%m-%d %H:%M:%S")
        ])

        # Order Items: usually 1 to 3 items
        num_items = weighted_choice([1, 2, 3, 4], [0.88, 0.08, 0.03, 0.01])
        order_total_price = 0.0
        order_total_freight = 0.0

        for item_idx in range(1, num_items + 1):
            prod = random.choice(products)
            pid = prod[0]
            cat_multiplier = prod[3]
            seller_id = random.choice(sellers)

            # Base price log-normal distribution around $85 with category weight
            raw_price = random.lognormvariate(4.0, 0.75) * cat_multiplier
            price = round(max(9.90, min(1499.0, raw_price)), 2)

            # Freight value based on customer state
            freight_base = 12.0 if cust_state == "SP" else 24.0
            freight = round(freight_base + random.uniform(2.0, 15.0), 2)

            ship_limit = order_time + datetime.timedelta(days=random.randint(4, 7))

            order_total_price += price
            order_total_freight += freight

            items_writer.writerow([
                order_id,
                item_idx,
                pid,
                seller_id,
                ship_limit.strftime("%Y-%m-%d %H:%M:%S"),
                price,
                freight
            ])

        # Order Payments
        total_payment = round(order_total_price + order_total_freight, 2)
        payment_type = weighted_choice(PAYMENT_TYPES, PAYMENT_WEIGHTS)
        installments = 1
        if payment_type == "credit_card":
            if total_payment > 250:
                installments = random.choice([2, 3, 4, 5, 6, 8, 10])
            elif total_payment > 80:
                installments = random.choice([1, 2, 3])

        payments_writer.writerow([
            order_id,
            1,
            payment_type,
            installments,
            total_payment
        ])

        # Order Reviews
        # If delivered late, 1-star reviews spike from ~8% to ~45%!
        if status == "delivered" and delivered_date:
            is_late = delivered_date > est_delivery_date
            if is_late:
                score = weighted_choice([1, 2, 3, 4, 5], [0.45, 0.22, 0.15, 0.10, 0.08])
            else:
                score = weighted_choice([1, 2, 3, 4, 5], [0.05, 0.04, 0.09, 0.22, 0.60])

            review_id = f"rev_{i:05d}"
            rev_create = delivered_date + datetime.timedelta(days=random.randint(1, 4))
            rev_answer = rev_create + datetime.timedelta(hours=random.randint(6, 72))

            reviews_writer.writerow([
                review_id,
                order_id,
                score,
                "Feedback" if score >= 4 else "Reclamacao",
                f"Review comment for order {order_id} with rating {score}/5",
                rev_create.strftime("%Y-%m-%d %H:%M:%S"),
                rev_answer.strftime("%Y-%m-%d %H:%M:%S")
            ])

    orders_file.close()
    items_file.close()
    payments_file.close()
    reviews_file.close()

    print(f"Generated complete Olist demo dataset in: {DATA_DIR}")
    return True


def seed_mysql_database(db_url):
    """
    Seeds a target MySQL database with the generated CSV files using SQLAlchemy.
    """
    try:
        from sqlalchemy import create_engine, text
        import pandas as pd
    except ImportError:
        print("SQLAlchemy and pandas required to seed MySQL database directly.")
        return False

    print(f"Connecting to database via {db_url.split('@')[-1]}...")
    engine = create_engine(db_url)

    # Load CSV files into DataFrames and insert
    files_to_tables = [
        ("product_category_name_translation.csv", "product_category_translation"),
        ("olist_sellers_dataset.csv", "sellers"),
        ("olist_products_dataset.csv", "products"),
        ("olist_customers_dataset.csv", "customers"),
        ("olist_orders_dataset.csv", "orders"),
        ("olist_order_items_dataset.csv", "order_items"),
        ("olist_order_payments_dataset.csv", "order_payments"),
        ("olist_order_reviews_dataset.csv", "order_reviews"),
    ]

    for fname, tbl in files_to_tables:
        fpath = DATA_DIR / fname
        if not fpath.exists():
            print(f"File {fname} not found. Skipping {tbl}...")
            continue
        df = pd.read_csv(fpath)
        print(f"Loading {len(df)} rows into `{tbl}`...")
        df.to_sql(tbl, con=engine, if_exists="append", index=False, chunksize=1000)

    print("MySQL database seed completed successfully.")
    return True


if __name__ == "__main__":
    generate_olist_demo_dataset()
    if len(sys.argv) > 1 and sys.argv[1] == "--mysql":
        import os
        from dotenv import load_dotenv
        load_dotenv()
        user = os.getenv("DB_USER", "root")
        pwd = os.getenv("DB_PASSWORD", "")
        host = os.getenv("DB_HOST", "localhost")
        port = os.getenv("DB_PORT", "3306")
        db = os.getenv("DB_NAME", "businesspulse360")
        url = f"mysql+pymysql://{user}:{pwd}@{host}:{port}/{db}"
        seed_mysql_database(url)
