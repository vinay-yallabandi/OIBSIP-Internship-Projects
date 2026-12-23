from pathlib import Path
import pandas as pd

BASE = Path(__file__).resolve().parents[1]
DATASET_DIR = BASE / "dataset"

SOURCE = DATASET_DIR / "Online Retail.xlsx"
OUTPUT = DATASET_DIR / "online_retail_cleaned.csv"

print("CUSTOMER SEGMENTATION - DATA CLEANING")
print("-" * 45)

df = pd.read_excel(SOURCE)

original_rows = len(df)
print("Original records:", original_rows)

# 1. Remove exact duplicate records
before = len(df)
df = df.drop_duplicates().copy()
print("Duplicate records removed:", before - len(df))

# 2. Remove missing Customer IDs
before = len(df)
df["CustomerID"] = pd.to_numeric(
    df["CustomerID"], errors="coerce"
)
df = df.dropna(subset=["CustomerID"]).copy()
print("Missing Customer IDs removed:", before - len(df))

# 3. Remove cancelled invoices
before = len(df)
cancelled = (
    df["InvoiceNo"].astype(str).str.strip()
    .str.upper().str.startswith("C")
)
df = df[~cancelled].copy()
print("Cancelled invoice records removed:", before - len(df))

# 4. Convert required columns to correct data types
before = len(df)

df["InvoiceDate"] = pd.to_datetime(
    df["InvoiceDate"], errors="coerce"
)
df["Quantity"] = pd.to_numeric(
    df["Quantity"], errors="coerce"
)
df["UnitPrice"] = pd.to_numeric(
    df["UnitPrice"], errors="coerce"
)

df = df.dropna(
    subset=["CustomerID", "InvoiceDate", "Quantity", "UnitPrice"]
).copy()

print("Invalid date/numeric records removed:", before - len(df))

# 5. Remove non-positive purchases
before = len(df)
df = df[
    (df["Quantity"] > 0) &
    (df["UnitPrice"] > 0)
].copy()

print("Non-positive purchase records removed:", before - len(df))

# 6. Prepare customer and revenue columns
df["CustomerID"] = df["CustomerID"].astype("int64")
df["TotalPrice"] = df["Quantity"] * df["UnitPrice"]

# 7. Save cleaned data separately
df.to_csv(OUTPUT, index=False, encoding="utf-8-sig")

print("-" * 45)
print("CLEANING COMPLETED SUCCESSFULLY")
print("Original records:", original_rows)
print("Cleaned records:", len(df))
print("Unique customers:", df["CustomerID"].nunique())
print("Unique invoices:", df["InvoiceNo"].nunique())
print("Date range:", df["InvoiceDate"].min(), "to", df["InvoiceDate"].max())
print("Total revenue:", round(df["TotalPrice"].sum(), 2))
print("Saved file:", OUTPUT)
