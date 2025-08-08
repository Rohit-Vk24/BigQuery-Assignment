import os
import random
import uuid
from datetime import datetime, timedelta
from dotenv import load_dotenv
from faker import Faker
from google.cloud import bigquery

# --- Load Environment Variables ---
# Make sure you have a .env file with your project details
load_dotenv()

# --- CONFIGURATION ---
GCP_PROJECT_ID = os.getenv("GCP_PROJECT_ID")
KEY_PATH = os.getenv("GCP_SA_KEY_FILE_PATH")
DATASET_ID = os.getenv("BIGQUERY_DATASET_ID")

# --- INITIALIZE CLIENTS ---
try:
    client = bigquery.Client.from_service_account_json(KEY_PATH, project=GCP_PROJECT_ID)
    fake = Faker()
    print("Configuration loaded and clients initialized successfully.")
except Exception as e:
    print(f"Error during initialization: {e}")
    exit()

# --- SCHEMA DEFINITIONS ---
# [cite_start]A dictionary holding the schema for each table [cite: 21, 24, 27, 30, 33, 36, 39]
schemas = {
    "users": [
        bigquery.SchemaField("user_id", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("username", "STRING"),
        bigquery.SchemaField("email", "STRING"),
        bigquery.SchemaField("country", "STRING"),
        bigquery.SchemaField("registration_date", "TIMESTAMP"),
        bigquery.SchemaField("status", "STRING"),
        bigquery.SchemaField("is_premium", "BOOLEAN"),
        bigquery.SchemaField("date_of_birth", "DATE"),
        bigquery.SchemaField("device_type", "STRING"),
        bigquery.SchemaField("last_login_time", "TIMESTAMP"),
    ],
    "products": [
        bigquery.SchemaField("product_id", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("sku", "STRING"),
        bigquery.SchemaField("category", "STRING"),
        bigquery.SchemaField("brand", "STRING"),
        bigquery.SchemaField("title", "STRING"),
        bigquery.SchemaField("price", "NUMERIC"),
        bigquery.SchemaField("weight", "NUMERIC"),
        bigquery.SchemaField("tags", "STRING", mode="REPEATED"),
        bigquery.SchemaField("dimensions", "RECORD", fields=[
            bigquery.SchemaField("height", "NUMERIC"),
            bigquery.SchemaField("width", "NUMERIC"),
            bigquery.SchemaField("depth", "NUMERIC"),
        ]),
        bigquery.SchemaField("origin_country", "STRING"),
        bigquery.SchemaField("available_since", "TIMESTAMP"),
        bigquery.SchemaField("rating", "NUMERIC"),
        bigquery.SchemaField("is_active", "BOOLEAN"),
    ],
    "orders": [
        bigquery.SchemaField("order_id", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("user_id", "STRING"),
        bigquery.SchemaField("order_date", "TIMESTAMP"),
        bigquery.SchemaField("shipping_address", "STRING"),
        bigquery.SchemaField("order_total", "NUMERIC"),
        bigquery.SchemaField("payment_method", "STRING"),
        bigquery.SchemaField("discount_code", "STRING"),
        bigquery.SchemaField("delivery_window", "STRING"),
        bigquery.SchemaField("order_status", "STRING"),
    ],
    "order_items": [
        bigquery.SchemaField("item_id", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("order_id", "STRING"),
        bigquery.SchemaField("product_id", "STRING"),
        bigquery.SchemaField("quantity", "INTEGER"),
        bigquery.SchemaField("unit_price", "NUMERIC"),
        bigquery.SchemaField("discount_amount", "NUMERIC"),
        bigquery.SchemaField("fulfillment_center", "STRING"),
        bigquery.SchemaField("batch_id", "STRING"),
        bigquery.SchemaField("is_gift_wrapped", "BOOLEAN"),
    ],
    "warehouses": [
        bigquery.SchemaField("warehouse_id", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("region", "STRING"),
        bigquery.SchemaField("manager_name", "STRING"),
        bigquery.SchemaField("capacity", "INTEGER"),
        bigquery.SchemaField("last_audit", "TIMESTAMP"),
        bigquery.SchemaField("is_automated", "BOOLEAN"),
        bigquery.SchemaField("temperature_controlled", "BOOLEAN"),
        bigquery.SchemaField("timezone", "STRING"),
        bigquery.SchemaField("operational_hours", "STRING"),
    ],
    "inventory_snapshots": [
        bigquery.SchemaField("snapshot_id", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("product_id", "STRING"),
        bigquery.SchemaField("warehouse_id", "STRING"),
        bigquery.SchemaField("recorded_at", "TIMESTAMP"),
        bigquery.SchemaField("available_stock", "INTEGER"),
        bigquery.SchemaField("reserved_stock", "INTEGER"),
        bigquery.SchemaField("safety_stock_threshold", "INTEGER"),
    ],
    "support_tickets": [
        bigquery.SchemaField("ticket_id", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("user_id", "STRING"),
        bigquery.SchemaField("order_id", "STRING"),
        bigquery.SchemaField("issue_type", "STRING"),
        bigquery.SchemaField("description", "STRING"),
        bigquery.SchemaField("created_at", "TIMESTAMP"),
        bigquery.SchemaField("resolved_at", "TIMESTAMP"),
        bigquery.SchemaField("support_agent", "STRING"),
        bigquery.SchemaField("resolution_status", "STRING"),
        bigquery.SchemaField("feedback_score", "INTEGER"),
    ]
}

# --- UTILITY FUNCTIONS ---
def create_tables():
    """Creates tables in BigQuery based on the defined schemas."""
    print("\n--- Creating Tables ---")
    for table_name, schema in schemas.items():
        table_ref = f"{GCP_PROJECT_ID}.{DATASET_ID}.{table_name}"
        table = bigquery.Table(table_ref, schema=schema)
        try:
            client.create_table(table)
            print(f"Table '{table_name}' created successfully.")
        except Exception as e:
            if "Already Exists" in str(e):
                print(f"Table '{table_name}' already exists. Skipping.")
            else:
                print(f"Error creating table '{table_name}': {e}")

def load_data_to_bigquery(table_name, data):
    """Loads a list of dictionary records into a specified BigQuery table."""
    if not data:
        print(f"No data to load for table '{table_name}'.")
        return
        
    print(f"Loading {len(data)} records into '{table_name}'...")
    table_ref = f"{GCP_PROJECT_ID}.{DATASET_ID}.{table_name}"
    job_config = bigquery.LoadJobConfig(
        schema=schemas[table_name],
        write_disposition=bigquery.WriteDisposition.WRITE_APPEND,
    )
    try:
        load_job = client.load_table_from_json(data, table_ref, job_config=job_config)
        load_job.result()
        print(f"Successfully loaded data into '{table_name}'.")
    except Exception as e:
        print(f"Error loading data into '{table_name}': {e}")

# --- DATA GENERATION FUNCTIONS ---
def generate_users_data(num_records):
    statuses = ['active', 'suspended', 'deleted']
    devices = ['mobile', 'desktop', 'tablet']
    data = []
    for _ in range(num_records):
        data.append({
            "user_id": str(uuid.uuid4()),
            "username": fake.user_name(),
            "email": fake.email(),
            "country": fake.country_code(),
            "registration_date": fake.past_datetime(start_date="-5y").isoformat(),
            "status": random.choice(statuses),
            "is_premium": fake.boolean(),
            "date_of_birth": fake.date_of_birth(minimum_age=18, maximum_age=90).isoformat(),
            "device_type": random.choice(devices),
            "last_login_time": fake.past_datetime(start_date="-30d").isoformat(),
        })
    return data

def generate_products_data(num_records):
    data = []
    for _ in range(num_records):
        data.append({
            "product_id": str(uuid.uuid4()),
            "sku": fake.ean(length=13),
            "category": fake.bs(),
            "brand": fake.company(),
            "title": fake.catch_phrase(),
            "price": round(random.uniform(5.0, 1000.0), 2),
            "weight": round(random.uniform(0.1, 50.0), 2),
            "tags": [fake.word() for _ in range(random.randint(1, 5))],
            "dimensions": {
                "height": round(random.uniform(1.0, 100.0), 1),
                "width": round(random.uniform(1.0, 100.0), 1),
                "depth": round(random.uniform(1.0, 100.0), 1),
            },
            "origin_country": fake.country_code(),
            "available_since": fake.past_datetime(start_date="-3y").isoformat(),
            "rating": round(random.uniform(1.0, 5.0), 1),
            "is_active": fake.boolean(chance_of_getting_true=85),
        })
    return data

def generate_orders_data(num_records, user_ids):
    statuses = ['pending', 'shipped', 'delivered', 'cancelled', 'returned']
    payment_methods = ['credit_card', 'paypal', 'bank_transfer', 'crypto']
    delivery_windows = ['8am-12pm', '12pm-4pm', '4pm-8pm']
    data = []
    for _ in range(num_records):
        data.append({
            "order_id": str(uuid.uuid4()),
            "user_id": random.choice(user_ids),
            "order_date": fake.past_datetime(start_date="-2y").isoformat(),
            "shipping_address": fake.address(),
            "order_total": round(random.uniform(20.0, 2000.0), 2),
            "payment_method": random.choice(payment_methods),
            "discount_code": fake.word().upper() if random.random() > 0.7 else None,
            "delivery_window": random.choice(delivery_windows),
            "order_status": random.choice(statuses),
        })
    return data

def generate_order_items_data(num_records, order_ids, product_ids):
    data = []
    for _ in range(num_records):
        unit_price = round(random.uniform(5.0, 1000.0), 2)
        quantity = random.randint(1, 5)
        data.append({
            "item_id": str(uuid.uuid4()),
            "order_id": random.choice(order_ids),
            "product_id": random.choice(product_ids),
            "quantity": quantity,
            "unit_price": unit_price,
            "discount_amount": round(unit_price * 0.1, 2) if random.random() > 0.8 else 0.0,
            "fulfillment_center": f"center-{random.randint(1, 10)}",
            "batch_id": str(uuid.uuid4()),
            "is_gift_wrapped": fake.boolean(),
        })
    return data

def generate_warehouses_data(num_records):
    hours = ["24/7", "9am-5pm", "8am-8pm"]
    data = []
    for _ in range(num_records):
        data.append({
            "warehouse_id": str(uuid.uuid4()),
            "region": fake.country_code(),
            "manager_name": fake.name(),
            "capacity": random.randint(10000, 500000),
            "last_audit": fake.past_datetime(start_date="-1y").isoformat(),
            "is_automated": fake.boolean(),
            "temperature_controlled": fake.boolean(),
            "timezone": fake.timezone(),
            "operational_hours": random.choice(hours),
        })
    return data
    
def generate_inventory_snapshots_data(num_records, product_ids, warehouse_ids):
    data = []
    for _ in range(num_records):
        available = random.randint(0, 1000)
        reserved = random.randint(0, available)
        data.append({
            "snapshot_id": str(uuid.uuid4()),
            "product_id": random.choice(product_ids),
            "warehouse_id": random.choice(warehouse_ids),
            "recorded_at": datetime.now().isoformat(),
            "available_stock": available,
            "reserved_stock": reserved,
            "safety_stock_threshold": random.randint(10, 50),
        })
    return data

def generate_support_tickets_data(num_records, user_ids, order_ids):
    issue_types = ['payment', 'delivery', 'quality', 'return', 'account']
    statuses = ['open', 'in_progress', 'resolved', 'closed']
    data = []
    for _ in range(num_records):
        created_at = fake.past_datetime(start_date="-1y")
        resolved_at = created_at + timedelta(days=random.randint(1, 14)) if random.random() > 0.3 else None
        data.append({
            "ticket_id": str(uuid.uuid4()),
            "user_id": random.choice(user_ids),
            "order_id": random.choice(order_ids) if random.random() > 0.2 else None,
            "issue_type": random.choice(issue_types),
            "description": fake.paragraph(nb_sentences=3),
            "created_at": created_at.isoformat(),
            "resolved_at": resolved_at.isoformat() if resolved_at else None,
            "support_agent": fake.name(),
            "resolution_status": random.choice(statuses),
            "feedback_score": random.randint(1, 5) if resolved_at else None,
        })
    return data

# --- MAIN EXECUTION BLOCK ---
if __name__ == "__main__":
    # [cite_start]Part 1: Create all tables [cite: 8, 48]
    create_tables()

    # [cite_start]Part 2: Generate data for parent tables (those without dependencies) [cite: 8, 47, 49]
    print("\n--- Generating Parent Data ---")
    users_data = generate_users_data(100)
    products_data = generate_products_data(200)
    warehouses_data = generate_warehouses_data(10)
    
    # Part 3: Load parent data into BigQuery
    print("\n--- Loading Parent Data ---")
    load_data_to_bigquery("users", users_data)
    load_data_to_bigquery("products", products_data)
    load_data_to_bigquery("warehouses", warehouses_data)

    # Part 4: Extract IDs needed for child tables
    user_ids = [u['user_id'] for u in users_data]
    product_ids = [p['product_id'] for p in products_data]
    warehouse_ids = [w['warehouse_id'] for w in warehouses_data]

    # Part 5: Generate data for child tables using parent IDs
    print("\n--- Generating Child and Dependent Data ---")
    orders_data = generate_orders_data(500, user_ids)
    load_data_to_bigquery("orders", orders_data) # Load immediately after generation
    
    order_ids = [o['order_id'] for o in orders_data]
    
    order_items_data = generate_order_items_data(1500, order_ids, product_ids)
    inventory_snapshots_data = generate_inventory_snapshots_data(5000, product_ids, warehouse_ids)
    support_tickets_data = generate_support_tickets_data(150, user_ids, order_ids)
    
    # Part 6: Load the remaining data
    print("\n--- Loading Remaining Data ---")
    load_data_to_bigquery("order_items", order_items_data)
    load_data_to_bigquery("inventory_snapshots", inventory_snapshots_data)
    load_data_to_bigquery("support_tickets", support_tickets_data)
    
    print("\n--- Script Finished Successfully! ---")