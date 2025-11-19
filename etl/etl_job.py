# etl/etl_job.py
import pandas as pd
from sqlalchemy import create_engine, text
from datetime import datetime

import os
DB_URI = os.getenv("DB_URI")
if DB_URI != None:
    engine = create_engine(DB_URI)

def load_csv(path, parse_dates=None):
    return pd.read_csv(path, parse_dates=parse_dates)

def transform_sales(df):
    df['sale_datetime'] = pd.to_datetime(df['sale_datetime'])
    df['date_key'] = df['sale_datetime'].dt.date
    df['cost_amt'] = df['qty'] * df['cost_price']
    df['profit_amt'] = df['total_amt'] - df['cost_amt']
    return df

def upsert_dim(df, table_name, con):
    # simple approach: replace table (OK for demo)
    df.to_sql(table_name, con=con, if_exists='append', index=False)

def append_fact(df, table_name, con):
    # remove duplicates vs primary key if present
    df.to_sql(table_name, con=con, if_exists='append', index=False)

def populate_date_dim(dates, con):
    df = pd.DataFrame({
        "date_key": dates
    })
    df['year'] = pd.to_datetime(df['date_key']).dt.year
    df['quarter'] = pd.to_datetime(df['date_key']).dt.quarter
    df['month'] = pd.to_datetime(df['date_key']).dt.month
    df['day'] = pd.to_datetime(df['date_key']).dt.day
    df['day_of_week'] = pd.to_datetime(df['date_key']).dt.weekday + 1
    df['is_weekend'] = df['day_of_week'].isin([6,7])
    df.to_sql('dim_date', con=con, if_exists='append', index=False)

def run():
    sales = load_csv("data/raw_sales.csv", parse_dates=['sale_datetime'])
    products = load_csv("data/products.csv")
    stores = load_csv("data/stores.csv")

    sales = transform_sales(sales)

    # dims
    dim_products = products[['product_id','product_name','category','cost_price','retail_price']].drop_duplicates()
    upsert_dim(dim_products, 'dim_products', engine)

    dim_stores = stores[['store_id','store_name','city']].drop_duplicates()
    upsert_dim(dim_stores, 'dim_stores', engine)

    # date dim: all dates in sales
    unique_dates = pd.to_datetime(sales['date_key'].unique()).date
    populate_date_dim(unique_dates, engine)

    # facts: keep needed columns
    fact_sales = sales[['sale_id','sale_datetime','store_id','product_id','qty','unit_price','discount_amt','total_amt','cost_amt','profit_amt','date_key']]
    # Append to fact table
    append_fact(fact_sales, 'fact_sales', engine)

    print("ETL finished.")

if __name__ == "__main__":
    run()
