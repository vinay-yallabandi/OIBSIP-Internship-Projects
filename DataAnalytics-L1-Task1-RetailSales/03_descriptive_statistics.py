
import pandas as pd

# Load cleaned dataset
df = pd.read_csv("output/retail_sales_cleaned.csv")

# Select meaningful numerical columns
numeric_columns = [
    "Age",
    "Quantity",
    "Price per Unit",
    "Total Amount"
]

# Calculate descriptive statistics
statistics = pd.DataFrame({
    "Mean": df[numeric_columns].mean(),
    "Median": df[numeric_columns].median(),
    "Mode": df[numeric_columns].mode().iloc[0],
    "Standard Deviation": df[numeric_columns].std()
})

# Display results
print("\nDESCRIPTIVE STATISTICS")
print(statistics.round(2))

# Save results
statistics.to_csv(
    "output/descriptive_statistics.csv"
)

print("\nStatistics saved successfully!")
