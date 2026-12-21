
import pandas as pd
import matplotlib.pyplot as plt

# Load cleaned dataset
df = pd.read_csv("output/retail_sales_cleaned.csv")

# Convert Date column into datetime
df["Date"] = pd.to_datetime(df["Date"], errors="coerce")

# Remove rows with invalid dates
df = df.dropna(subset=["Date"])

# --------------------------------
# MONTHLY SALES ANALYSIS
# --------------------------------

monthly_sales = (
    df.groupby(df["Date"].dt.to_period("M"))["Total Amount"]
    .sum()
    .reset_index()
)

monthly_sales.columns = ["Month", "Total Sales"]
monthly_sales["Month"] = monthly_sales["Month"].astype(str)

print("\nMONTHLY SALES")
print(monthly_sales)

# Save monthly sales
monthly_sales.to_csv("output/monthly_sales.csv", index=False)

# Monthly sales chart
plt.figure(figsize=(12, 5))
plt.plot(
    monthly_sales["Month"],
    monthly_sales["Total Sales"],
    marker="o"
)

plt.title("Monthly Sales Trend")
plt.xlabel("Month")
plt.ylabel("Total Sales")
plt.xticks(rotation=45)
plt.tight_layout()

plt.savefig("output/monthly_sales_trend.png")
plt.show()
plt.close()

# --------------------------------
# QUARTERLY SALES ANALYSIS
# --------------------------------

quarterly_sales = (
    df.groupby(df["Date"].dt.to_period("Q"))["Total Amount"]
    .sum()
    .reset_index()
)

quarterly_sales.columns = ["Quarter", "Total Sales"]
quarterly_sales["Quarter"] = quarterly_sales["Quarter"].astype(str)

print("\nQUARTERLY SALES")
print(quarterly_sales)

# Save quarterly sales
quarterly_sales.to_csv("output/quarterly_sales.csv", index=False)

# Quarterly sales chart
plt.figure(figsize=(9, 5))
plt.bar(
    quarterly_sales["Quarter"],
    quarterly_sales["Total Sales"]
)

plt.title("Quarterly Sales Trend")
plt.xlabel("Quarter")
plt.ylabel("Total Sales")
plt.tight_layout()

plt.savefig("output/quarterly_sales_trend.png")
plt.show()
plt.close()

# --------------------------------
# HIGHEST SALES PERIOD
# --------------------------------

best_month = monthly_sales.loc[
    monthly_sales["Total Sales"].idxmax()
]

best_quarter = quarterly_sales.loc[
    quarterly_sales["Total Sales"].idxmax()
]

print("\nHIGHEST SALES MONTH:")
print(best_month)

print("\nHIGHEST SALES QUARTER:")
print(best_quarter)

print("\nSales analysis completed successfully!")
