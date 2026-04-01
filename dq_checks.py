import pandas as pd
import json
import os


def _to_float(val):
    try:
        return float(val)
    except (TypeError, ValueError):
        return None


def check_numeric_range(series, col, min_val, max_val, results):
    numeric = series.apply(_to_float)
    invalid = numeric[(numeric < min_val) | (numeric > max_val)].count()
    status = "PASS" if invalid == 0 else "FAIL"
    results.append({"check": f"{col}_range", "status": status,
                   "detail": f"{invalid} out-of-range values"})


def run_dq_checks(silver_path="data/silver_clean.csv"):
    if not os.path.exists(silver_path):
        print(f"[DQ] File not found: {silver_path} — skipping")
        return

    df = pd.read_csv(silver_path)
    results = []
    total = len(df)

    # Null checks
    for col in ["order_id", "product_name", "order_date", "total_amount"]:
        if col in df.columns:
            null_pct = df[col].isna().sum() / total
            status = "PASS" if null_pct <= 0.05 else "FAIL"
            results.append({"check": f"{col}_null",
                            "status": status,
                            "detail": f"{null_pct:.1%} nulls"})

    # Duplicate check
    dupes = df.duplicated(subset=["order_id"]).sum(
    ) if "order_id" in df.columns else 0
    results.append({"check": "order_id_unique", "status": "PASS" if dupes == 0 else "FAIL",
                    "detail": f"{dupes} duplicates"})

    # Range checks
    if "total_amount" in df.columns:
        check_numeric_range(
            df["total_amount"],
            "total_amount",
            0,
            10000000,
            results)
    if "quantity" in df.columns:
        check_numeric_range(df["quantity"], "quantity", 1, 100, results)

    passed = sum(1 for r in results if r["status"] == "PASS")
    score = round(passed / len(results) * 100, 1) if results else 0
    print(f"[DQ] Score: {score}% | PASS: {passed} | Total: {len(results)}")

    os.makedirs("data", exist_ok=True)
    with open("data/dq_results.json", "w") as f:
        json.dump({"score": score, "results": results}, f, indent=2)


if __name__ == "__main__":
    run_dq_checks()
