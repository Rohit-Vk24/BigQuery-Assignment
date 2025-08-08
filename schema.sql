-- This script is designed for Google BigQuery

-- Table: users [cite: 22, 23]
CREATE TABLE ecommerce_assignment.users (
    user_id STRING NOT NULL,
    username STRING,
    email STRING,
    country STRING,
    registration_date TIMESTAMP,
    status STRING, -- 'active', 'suspended', 'deleted'
    is_premium BOOL,
    date_of_birth DATE,
    device_type STRING,
    last_login_time TIMESTAMP
);

-- Table: products [cite: 25, 26]
CREATE TABLE ecommerce_assignment.products (
    product_id STRING NOT NULL,
    sku STRING,
    category STRING,
    brand STRING,
    title STRING,
    price NUMERIC,
    weight NUMERIC,
    tags ARRAY<STRING>,
    dimensions STRUCT<height NUMERIC, width NUMERIC, depth NUMERIC>,
    origin_country STRING,
    available_since TIMESTAMP,
    rating NUMERIC,
    is_active BOOL
);

-- Table: orders [cite: 28, 29]
CREATE TABLE ecommerce_assignment.orders (
    order_id STRING NOT NULL,
    user_id STRING, -- FK to users
    order_date TIMESTAMP,
    shipping_address STRING,
    order_total NUMERIC,
    payment_method STRING,
    discount_code STRING,
    delivery_window STRING,
    order_status STRING -- 'pending', 'shipped', 'delivered'
);

-- Table: order_items [cite: 31, 32]
CREATE TABLE ecommerce_assignment.order_items (
    item_id STRING NOT NULL,
    order_id STRING, -- FK to orders
    product_id STRING, -- FK to products
    quantity INT64,
    unit_price NUMERIC,
    discount_amount NUMERIC,
    fulfillment_center STRING,
    batch_id STRING,
    is_gift_wrapped BOOL
);

-- Table: warehouses [cite: 37, 38]
CREATE TABLE ecommerce_assignment.warehouses (
    warehouse_id STRING NOT NULL,
    region STRING,
    manager_name STRING,
    capacity INT64,
    last_audit TIMESTAMP,
    is_automated BOOL,
    temperature_controlled BOOL,
    timezone STRING,
    operational_hours STRING
);

-- Table: inventory_snapshots [cite: 34, 35]
CREATE TABLE ecommerce_assignment.inventory_snapshots (
    snapshot_id STRING NOT NULL,
    product_id STRING, -- FK to products
    warehouse_id STRING, -- FK to warehouses
    recorded_at TIMESTAMP,
    available_stock INT64,
    reserved_stock INT64,
    safety_stock_threshold INT64
);

-- Table: support_tickets [cite: 40, 41]
CREATE TABLE ecommerce_assignment.support_tickets (
    ticket_id STRING NOT NULL,
    user_id STRING, -- FK to users
    order_id STRING, -- FK to orders
    issue_type STRING,
    description STRING,
    created_at TIMESTAMP,
    resolved_at TIMESTAMP,
    support_agent STRING,
    resolution_status STRING,
    feedback_score INT64
);