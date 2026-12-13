import pandas as pd
from sqlalchemy import create_engine, text

import os
engine = create_engine(os.getenv("DB_URL", f"mssql+pymssql://sa:{os.getenv('MSSQL_SA_PASSWORD', '')}@localhost:1433/olist"))
DATA = os.getenv("DATA_DIR", "data")

# order matters: parents before children (because of the FKs)
FILES = [
    ("customers",      "olist_customers_dataset.csv",      ["customer_id"]),
    ("sellers",        "olist_sellers_dataset.csv",        ["seller_id"]),
    ("products",       "olist_products_dataset.csv",       ["product_id"]),
    ("product_category_name_translation", "product_category_name_translation.csv", ["product_category_name"]),
    ("orders",         "olist_orders_dataset.csv",         ["order_id"]),
    ("order_items",    "olist_order_items_dataset.csv",    ["order_id", "order_item_id"]),
    ("order_payments", "olist_order_payments_dataset.csv", ["order_id", "payment_sequential"]),
    ("order_reviews",  "olist_order_reviews_dataset.csv",  ["review_id", "order_id"]),
    ("geolocation",    "olist_geolocation_dataset.csv",    None),
]

for table, file, pk in FILES:
    # idempotent: skip tables that already have data
    with engine.connect() as conn:
        count = conn.execute(text(f"SELECT COUNT(*) FROM dbo.{table}")).scalar()
    if count > 0:
        print(f"⏭  {table}: already has {count} rows, skipping")
        continue

    df = pd.read_csv(f"{DATA}/{file}", dtype=str)    # read all as text first (keeps zip leading zeros)
    if pk:
        df = df.drop_duplicates(subset=pk)            # real data has duplicates -> would break the PK
    df.to_sql(table, engine, schema="dbo", if_exists="append",
              index=False, chunksize=5000)            # chunks = works for big files
    print(f"✅ {table}: {len(df)} rows loaded")