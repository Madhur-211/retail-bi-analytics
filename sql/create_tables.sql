-- sql/create_tables.sql
CREATE TABLE IF NOT EXISTS dim_products (
  product_id INT PRIMARY KEY,
  product_name TEXT,
  category TEXT,
  cost_price NUMERIC,
  retail_price NUMERIC
);

CREATE TABLE IF NOT EXISTS dim_stores (
  store_id INT PRIMARY KEY,
  store_name TEXT,
  city TEXT
);

CREATE TABLE IF NOT EXISTS dim_date (
  date_key DATE PRIMARY KEY,
  year INT,
  quarter INT,
  month INT,
  day INT,
  day_of_week INT,
  is_weekend BOOLEAN
);

CREATE TABLE IF NOT EXISTS fact_sales (
  sale_id BIGINT PRIMARY KEY,
  sale_datetime TIMESTAMP,
  store_id INT,
  product_id INT,
  qty INT,
  unit_price NUMERIC,
  discount_amt NUMERIC,
  total_amt NUMERIC,
  cost_amt NUMERIC,
  profit_amt NUMERIC,
  date_key DATE
);
