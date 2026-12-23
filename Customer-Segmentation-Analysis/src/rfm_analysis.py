from pathlib import Path
import pandas as pd

BASE = Path(__file__).resolve().parents[1]

INPUT = BASE / "dataset" / "online_retail_cleaned.csv"
OUTPUT = BASE / "outputs" / "rfm_customer_metrics.csv"

print("CUSTOMER RFM ANALYSIS")
print("-" * 45)

df = pd.read_csv(INPUT)
df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])

# Reference date: one day after the latest transaction
snapshot_date = df["InvoiceDate"].max() + pd.Timedelta(days=1)

# Calculate customer-level RFM metrics
rfm = df.groupby("CustomerID", as_index=False).agg(
    LastPurchaseDate=("InvoiceDate", "max"),
    Frequency=("InvoiceNo", "nunique"),
    Monetary=("TotalPrice", "sum")
)

# Calculate Recency
rfm["Recency"] = (
    snapshot_date - rfm["LastPurchaseDate"]
).dt.days

# Arrange columns
rfm = rfm[
    ["CustomerID", "Recency", "Frequency", "Monetary", "LastPurchaseDate"]
]

rfm["Monetary"] = rfm["Monetary"].round(2)

# Sort customers by monetary value
rfm = rfm.sort_values(
    "Monetary", ascending=False
).reset_index(drop=True)

# Save RFM metrics
rfm.to_csv(OUTPUT, index=False, encoding="utf-8-sig")

print("Reference Date:", snapshot_date)
print("Total Customers:", len(rfm))
print("Average Recency:", round(rfm["Recency"].mean(), 2))
print("Average Frequency:", round(rfm["Frequency"].mean(), 2))
print("Average Monetary:", round(rfm["Monetary"].mean(), 2))

print("\nFirst 10 Customer RFM Records:")
print(rfm.head(10).to_string(index=False))

print("\nRFM ANALYSIS COMPLETED SUCCESSFULLY")
print("Saved File:", OUTPUT)
