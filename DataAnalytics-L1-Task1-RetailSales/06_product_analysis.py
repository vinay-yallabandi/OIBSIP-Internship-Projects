
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# Create output folder
Path("output").mkdir(exist_ok=True)

# Load cleaned dataset
df = pd.read_csv("output/retail_sales_cleaned.csv")

# --------------------------------
# PRODUCT CATEGORY REVENUE ANALYSIS
# --------------------------------

category_summary = df.groupby("Product Category").agg(
    Total_Revenue=("Total Amount", "sum"),
    Total_Quantity=("Quantity", "sum"),
    Total_Transactions=("Transaction ID", "count")
).reset_index()

# Sort categories by revenue
category_summary = category_summary.sort_values(
    by="Total_Revenue",
    ascending=False
)

print("\nPRODUCT CATEGORY ANALYSIS")
print(category_summary.to_string(index=False))

# Save category results
category_summary.to_csv(
    "output/product_category_analysis.csv",
    index=False
)

# --------------------------------
# REVENUE BY CATEGORY CHART
# --------------------------------

plt.figure(figsize=(9, 5))

plt.bar(
    category_summary["Product Category"],
    category_summary["Total_Revenue"]
)

plt.title("Revenue by Product Category")
plt.xlabel("Product Category")
plt.ylabel("Total Revenue")
plt.tight_layout()

plt.savefig("output/revenue_by_category.png")
plt.close()

# --------------------------------
# QUANTITY BY CATEGORY CHART
# --------------------------------

plt.figure(figsize=(9, 5))

plt.bar(
    category_summary["Product Category"],
    category_summary["Total_Quantity"]
)

plt.title("Quantity Sold by Product Category")
plt.xlabel("Product Category")
plt.ylabel("Total Quantity Sold")
plt.tight_layout()

plt.savefig("output/quantity_by_category.png")
plt.close()

# --------------------------------
# BEST PERFORMING CATEGORY
# --------------------------------

best_category = category_summary.iloc[0]

print("\nBEST PERFORMING CATEGORY:")
print(best_category.to_string())

print("\nProduct category analysis completed successfully!")
