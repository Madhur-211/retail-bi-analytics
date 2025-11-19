# data/generate_data.py
from faker import Faker
import random
import pandas as pd
from datetime import datetime, timedelta

fake = Faker()
F = 10000  # number of transactions

products = []
for pid in range(1,101):  # 100 products
    products.append({
        "product_id": pid,
        "product_name": f"Product {pid}",
        "category": random.choice(["Beverages","Snacks","Household","Personal Care","Grocery"]),
        "cost_price": round(random.uniform(10,200),2),
        "retail_price": None
    })
for p in products:
    p["retail_price"] = round(p["cost_price"] * random.uniform(1.2,2.5),2)

stores = [{"store_id": s, "store_name": f"Store {s}", "city": random.choice(["Delhi","Mumbai","Bengaluru","Kolkata","Chennai"])} for s in range(1,6)]

tx_rows = []
start = datetime.now() - timedelta(days=90)
for i in range(1, F+1):
    dt = start + timedelta(minutes=random.randint(0, 90*24*60))
    prod = random.choice(products)
    store = random.choice(stores)
    qty = random.randint(1,5)
    unit_price = prod["retail_price"] * (1 if random.random() > 0.05 else 0.9)  # small discount sometimes
    discount_amt = round((prod["retail_price"] - unit_price) * qty, 2)
    total_amt = round(unit_price*qty,2)
    tx_rows.append({
        "sale_id": i,
        "sale_datetime": dt.strftime("%Y-%m-%d %H:%M:%S"),
        "store_id": store["store_id"],
        "store_name": store["store_name"],
        "product_id": prod["product_id"],
        "product_name": prod["product_name"],
        "category": prod["category"],
        "qty": qty,
        "unit_price": round(unit_price,2),
        "discount_amt": discount_amt,
        "cost_price": prod["cost_price"],
        "total_amt": total_amt
    })

pd.DataFrame(tx_rows).to_csv("data/raw_sales.csv", index=False)
pd.DataFrame(products).to_csv("data/products.csv", index=False)
pd.DataFrame(stores).to_csv("data/stores.csv", index=False)
print("Generated data/raw_sales.csv ({} rows)".format(len(tx_rows)))
