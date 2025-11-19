📊 Retail BI Analytics Project

A complete end-to-end mini data-warehouse & analytics system using PostgreSQL, Python, and Power BI

🧩 Overview

This project demonstrates how to build a small but realistic Retail Business Intelligence (BI) pipeline:

Synthetic data generation (Python + Faker)

PostgreSQL data warehouse (fact & dimension tables)

ETL loading scripts

Power BI dashboard for sales insights

RFM Segmentation (Machine Learning) using Python

Optional: Save cluster outputs back into Postgres or load CSV into Power BI

This is beginner-friendly but models real-world BI workflow.

📁 Project Structure
retail-bi/
│
├── sql/
│ ├── create_tables.sql
│ └── drop_tables.sql
│
├── models/
│ ├── generate_data.py
│ ├── load_to_db.py
│ ├── rfm.py
│ └── rfm_segments.csv (auto-generated)
│
├── dashboards/
│ └── retail_bi.pbix
│
└── README.md

🗄️ PHASE 1 — Create PostgreSQL Database

1. Open psql:
   psql -U postgres

2. Create database & user:
   CREATE DATABASE retail_dw;
   CREATE USER retail_user WITH PASSWORD 'retail_pass';
   GRANT ALL PRIVILEGES ON DATABASE retail_dw TO retail_user;

📦 PHASE 2 — Create Tables

Run the SQL script:

psql -U retail_user -d retail_dw -f sql/create_tables.sql

Tables created:

dim_products

dim_stores

dim_date

fact_sales

🧪 PHASE 3 — Generate Synthetic Data

Run data generator:

python models/generate_data.py

This produces CSV files:

products.csv

stores.csv

date.csv

sales.csv

🔄 PHASE 4 — Load Data into PostgreSQL
python models/load_to_db.py

This loads all CSV files into your dimensional schema.

📈 PHASE 5 — Build Power BI Dashboard
Steps:

Open Power BI Desktop

Get Data → PostgreSQL Database

Connect to:

Server: localhost

Database: retail_dw

Import the following tables:

fact_sales

dim_products

dim_stores

dim_date

Create Relationships:
fact_sales.product_id → dim_products.product_id
fact_sales.store_id → dim_stores.store_id
fact_sales.date_key → dim_date.date_key

Build Dashboard Pages:
📌 PAGE 1: Executive Overview

KPI Cards:

Total Sales (sum total_amt)

Profit (sum profit_amt)

Total Transactions (count sale_id)

Line Chart:
Revenue by date

Bar Chart:
Sales by store

Slicer:
Date range, Store

📌 PAGE 2: Category & Product Analytics

Treemap:

Total Sales by Category

Table:

product_name, category, total_amt, profit_amt

Slicer:

Category

🤖 PHASE 6 — RFM (Recency, Frequency, Monetary) Segmentation

1. Run the script:
   python models/rfm.py

This loads sales data from Postgres, computes RFM per customer, applies KMeans clustering, and generates:

models/rfm_segments.csv

If you have no customer_id in fact_sales, you can:
✔ Add random customer IDs in data generator
✔ Or skip this phase

📥 PHASE 7 — Load RFM Segments into Power BI
Method A: Load CSV (simple)

Power BI → Get Data → Text/CSV → models/rfm_segments.csv

Method B: Load Postgres Table

Set SAVE_TO_DB = True in rfm.py and run the script.

Create RFM Visuals:
📌 PAGE 3: RFM Segmentation
1️⃣ Segment Count

Bar Chart:

Axis: segment

Values: DISTINCTCOUNT(customer_id)

2️⃣ Average Monetary by Segment

Column Chart:

Axis: segment

Values: Average(monetary)

3️⃣ Recency vs Frequency Scatter

Scatter Plot:

X-axis: recency

Y-axis: frequency

Details: customer_id

Legend: segment

Size: monetary (optional)

🔧 Requirements

Install dependencies:

pip install pandas sqlalchemy psycopg2 faker scikit-learn

🚀 How to Run Everything (Quick Start)

# 1. Generate data

python models/generate_data.py

# 2. Load to Postgres

python models/load_to_db.py

# 3. Compute RFM segments

python models/rfm.py

# 4. Build dashboards using Power BI

open dashboards/retail_bi.pbix

📜 License

This project is open source. Use it for learning, academic projects, or portfolio work.
