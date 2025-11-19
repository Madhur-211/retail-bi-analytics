# models/rfm.py
"""
Run this after ETL, with Postgres running and fact_sales populated.
Generates RFM table and clusters customers into segments using KMeans.
Saves output to models/rfm_segments.csv (and optionally to Postgres).
"""

import pandas as pd
import numpy as np
from sqlalchemy import create_engine
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
import os

# CONFIG — edit if needed
import os
DB_URI = os.getenv("DB_URI")
OUTPUT_CSV = "models/rfm_segments.csv"
SAVE_TO_DB = False   # change to True if you want to write segments back to Postgres
TARGET_TABLE = "rfm_segments"  # used only if SAVE_TO_DB=True
N_CLUSTERS = 4

if DB_URI != None:
    engine = create_engine(DB_URI)

def load_sales():
    # Try to load customer_id if present, otherwise we'll synthesize it.
    qry = """
    SELECT sale_id, sale_datetime::date AS date, total_amt,
           CASE WHEN column_name IS NOT NULL THEN customer_id ELSE NULL END AS customer_id
    FROM fact_sales
    """
    # simpler approach: just read all and check columns
    df = pd.read_sql("SELECT * FROM fact_sales", engine)
    return df

def ensure_customer_id(df):
    if 'customer_id' in df.columns and df['customer_id'].notna().any():
        # There are customer_ids, keep them
        df = df[df['customer_id'].notna()].copy()
        df['customer_id'] = df['customer_id'].astype(int)
        return df
    # Otherwise, create synthetic customer IDs by hashing sale_id or assigning random
    rng = np.random.default_rng(seed=42)
    # Option 1: deterministic pseudo-customers by hashing product+store to get repeat buyers
    # Fall back: assign a random customer id in range
    df = df.copy()
    df['customer_id'] = rng.integers(1, 2001, size=len(df))  # 2000 unique synthetic customers
    return df

def compute_rfm(df):
    # Ensure date column is datetime.date
    df['date'] = pd.to_datetime(df['sale_datetime']).dt.date if 'sale_datetime' in df.columns else pd.to_datetime(df['date']).dt.date
    # snapshot date = max(date) + 1 day (most recent date as reference)
    snapshot_date = pd.to_datetime(df['date']).max() + pd.Timedelta(days=1)
    # Aggregate per customer
    rfm = df.groupby('customer_id').agg(
        recency = ('date', lambda x: (snapshot_date - pd.to_datetime(x).max()).days),
        frequency = ('sale_id', 'nunique'),   # count distinct sales as frequency
        monetary = ('total_amt', 'sum')
    ).reset_index()
    # Clean / fill
    rfm['monetary'] = rfm['monetary'].fillna(0)
    return rfm, snapshot_date.date()

def scale_and_cluster(rfm, n_clusters=N_CLUSTERS):
    X = rfm[['recency','frequency','monetary']].copy()
    # log transform monetary (optional) to reduce skew
    X['monetary'] = X['monetary'].replace(0, 1)  # avoid log(0)
    X['monetary_log'] = np.log(X['monetary'])
    # choose features: recency (smaller = better), frequency (larger = better), monetary_log
    X_model = X[['recency','frequency','monetary_log']].values
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X_model)
    kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
    labels = kmeans.fit_predict(X_scaled)
    return labels, kmeans, scaler

def label_segments(rfm):
    # Simple human-readable segment names based on cluster numeric labels (you can refine later)
    # For now, create a label placeholder — we'll map later via cluster characteristics.
    rfm['segment'] = rfm['cluster'].map(lambda x: f"Segment {int(x)}")
    return rfm

def save_output(rfm, snapshot_date):
    # add snapshot date
    rfm['snapshot_date'] = pd.to_datetime(snapshot_date)
    os.makedirs(os.path.dirname(OUTPUT_CSV), exist_ok=True)
    rfm.to_csv(OUTPUT_CSV, index=False)
    print(f"Saved {OUTPUT_CSV} ({len(rfm)} rows).")
    if SAVE_TO_DB:
        # write to postgres (overwrite)
        rfm.to_sql(TARGET_TABLE, engine, if_exists='replace', index=False)
        print(f"Saved to DB table {TARGET_TABLE}.")

def summarize_clusters(rfm, labels, kmeans):
    rfm['cluster'] = labels
    summary = rfm.groupby('cluster').agg(
        customers=('customer_id','count'),
        recency_mean=('recency','mean'),
        frequency_mean=('frequency','mean'),
        monetary_mean=('monetary','mean')
    ).reset_index().sort_values('cluster')
    print("\nCluster summary:")
    print(summary)
    return rfm, summary

def main():
    df = load_sales()
    if df.empty:
        print("No sales data found in fact_sales. Run ETL first.")
        return
    df = ensure_customer_id(df)
    rfm, snapshot_date = compute_rfm(df)
    labels, kmeans, scaler = scale_and_cluster(rfm)
    rfm, summary = summarize_clusters(rfm, labels, kmeans)
    # Optionally create more descriptive labels based on cluster stats
    # Example heuristic (simple):
    cluster_order = summary.sort_values(['monetary_mean','frequency_mean'], ascending=False)['cluster'].tolist()
    label_map = {}
    descs = ["Champions","Loyal","Potential","At Risk"]  # adjust count to n_clusters
    for i, c in enumerate(cluster_order):
        label_map[c] = descs[i] if i < len(descs) else f"Segment {i+1}"
    rfm['segment_label'] = rfm['cluster'].map(label_map)
    save_output(rfm, snapshot_date)
    print("\nTop 5 customers with segments:")
    print(rfm.sort_values('monetary', ascending=False).head(5))

if __name__ == "__main__":
    main()
