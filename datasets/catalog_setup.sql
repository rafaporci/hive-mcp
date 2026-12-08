-- Educational Hive catalog for the customer-orders MCP example.
-- Run this script outside MCP using Beeline or the Hive CLI.

DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS customers;

CREATE TABLE customers (
    customer_id STRING COMMENT 'Stable logical identifier for a customer across all versions',
    customer_version INT COMMENT 'Version number for this customer snapshot; starts at 1',
    customer_name STRING COMMENT 'Display name in this version of the customer record',
    email STRING COMMENT 'Email address in this version of the customer record',
    country_code STRING COMMENT 'ISO 3166-1 alpha-2 country code',
    created_at TIMESTAMP COMMENT 'Timestamp when this customer version was created',
    valid_from TIMESTAMP COMMENT 'Start of the period during which this version was valid',
    valid_to TIMESTAMP COMMENT 'Exclusive end of validity; NULL means valid indefinitely',
    is_current BOOLEAN COMMENT 'TRUE only for the latest version of the logical customer'
)
COMMENT 'Type-2-style customer dimension with multiple historical versions per customer_id'
STORED AS ORC
TBLPROPERTIES (
    'catalog.entity' = 'customer',
    'catalog.grain' = 'one row per customer_id and customer_version',
    'catalog.logical_key' = 'customer_id',
    'catalog.physical_key' = 'customer_id,customer_version',
    'catalog.current_snapshot_filter' = 'is_current = true',
    'catalog.temporal_join' = 'orders.buyer_id = customers.customer_id AND orders.order_ts >= customers.valid_from AND (customers.valid_to IS NULL OR orders.order_ts < customers.valid_to)',
    'catalog.versioning_note' = 'created_at records version creation; choose row-version counts or distinct logical-customer counts according to the analytical question'
);

CREATE TABLE orders (
    order_id STRING COMMENT 'Unique order identifier',
    buyer_id STRING COMMENT 'Logical customer identifier; joins to customers.customer_id, not a physical customer row version',
    order_ts TIMESTAMP COMMENT 'Timestamp when the order was placed',
    order_status STRING COMMENT 'Order lifecycle status such as COMPLETED, SHIPPED, or CANCELLED',
    order_total DECIMAL(12,2) COMMENT 'Order total in the specified currency',
    currency_code STRING COMMENT 'ISO 4217 currency code for order_total'
)
COMMENT 'One row per customer order; buyer_id references the logical customer identity'
STORED AS ORC
TBLPROPERTIES (
    'catalog.entity' = 'order',
    'catalog.grain' = 'one row per order_id',
    'catalog.logical_key' = 'order_id',
    'catalog.customer_join' = 'orders.buyer_id = customers.customer_id',
    'catalog.version_note' = 'Join to customers with is_current = true for the current customer snapshot, or use valid_from/valid_to for point-in-time analysis'
);

INSERT INTO TABLE customers VALUES
('C001', 1, 'Ana Silva', 'ana.silva@example.com', 'PT', '2024-01-15 09:00:00', '2024-01-15 09:00:00', '2024-06-03 14:30:00', false),
('C001', 2, 'Ana Martins Silva', 'ana.martins@example.com', 'PT', '2024-06-03 14:30:00', '2024-06-03 14:30:00', NULL, true),
('C002', 1, 'Bruno Costa', 'bruno.costa@example.com', 'PT', '2024-02-20 10:15:00', '2024-02-20 10:15:00', NULL, true),
('C003', 1, 'Carla Mendes', 'carla.mendes@example.com', 'ES', '2024-03-05 16:45:00', '2024-03-05 16:45:00', '2024-09-10 11:00:00', false),
('C003', 2, 'Carla M. Mendes', 'carla.mendes@example.com', 'PT', '2024-09-10 11:00:00', '2024-09-10 11:00:00', NULL, true),
('C004', 1, 'Diogo Rocha', 'diogo.rocha@example.com', 'BR', '2024-11-18 08:20:00', '2024-11-18 08:20:00', NULL, true);

INSERT INTO TABLE orders VALUES
('O1001', 'C001', '2024-02-02 12:10:00', 'COMPLETED', 49.90, 'EUR'),
('O1002', 'C001', '2024-07-12 18:25:00', 'SHIPPED', 125.00, 'EUR'),
('O1003', 'C001', '2024-10-04 09:40:00', 'COMPLETED', 79.50, 'EUR'),
('O1004', 'C002', '2024-04-08 13:00:00', 'CANCELLED', 20.00, 'EUR'),
('O1005', 'C002', '2024-05-21 15:35:00', 'COMPLETED', 220.00, 'EUR'),
('O1006', 'C003', '2024-05-17 10:05:00', 'COMPLETED', 35.75, 'EUR'),
('O1007', 'C003', '2024-09-25 17:50:00', 'COMPLETED', 91.20, 'EUR'),
('O1008', 'C004', '2024-12-01 11:30:00', 'SHIPPED', 310.00, 'BRL');
