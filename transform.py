import pandas as pd
import hashlib
import os

RAW_PATH = "data/retail_sales_raw.csv"
SILVER_PATH = "data/silver_clean.csv"
GOLD_PATH = "data/gold_aggregated.csv"


def hash_pii(val):
    if pd.isna(val):
        return None
    return hashlib.sha256(str(val).encode()).hexdigest()


def run_transform():
    df = pd.read_csv(RAW_PATH)
    # Bronze - raw load
    print(f"[Bronze] Loaded {len(df)} rows")

    # Silver - clean & mask PII
    df["customer_id"] = df["customer_id"].apply(hash_pii)
    df["total_amount"] = pd.to_numeric(df["total_amount"], errors="coerce")
    df["unit_price"] = pd.to_numeric(df["unit_price"], errors="coerce")
    df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce")
    df["total_amount"].fillna(df["unit_price"] * df["quantity"], inplace=True)
    df.drop_duplicates(subset=["order_id"], inplace=True)
    df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce")
    os.makedirs("data", exist_ok=True)
    df.to_csv(SILVER_PATH, index=False)
    print(f"[Silver] {len(df)} rows saved")

    # Gold - daily aggregations
    gold = df.groupby(["order_date", "category", "city"]).agg(
        total_revenue=("total_amount", "sum"),
        total_units=("quantity", "sum"),
        order_count=("order_id", "count"),
        avg_order_value=("total_amount", "mean")
    ).reset_index()
    gold.to_csv(GOLD_PATH, index=False)
    print(f"[Gold] {len(gold)} aggregated rows saved")


if __name__ == "__main__":
    run_transform()
