
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

# Create output folder
Path("output").mkdir(exist_ok=True)

# Load cleaned dataset
df = pd.read_csv("output/retail_sales_cleaned.csv")

# Select relevant numerical columns
numeric_columns = [
    "Age",
    "Quantity",
    "Price per Unit",
    "Total Amount"
]

# Calculate correlation
correlation = df[numeric_columns].corr()

# Display correlation in Terminal
print("\nCORRELATION MATRIX")
print(correlation.round(2))

# Save correlation values
correlation.to_csv("output/correlation_matrix.csv")

# Create heatmap
plt.figure(figsize=(9, 6))

sns.heatmap(
    correlation,
    annot=True,
    cmap="coolwarm",
    fmt=".2f",
    linewidths=0.5,
    vmin=-1,
    vmax=1
)

plt.title("Retail Sales Correlation Heatmap")
plt.tight_layout()

# Save chart
plt.savefig(
    "output/correlation_heatmap.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()

print("\nCorrelation matrix and heatmap saved successfully!")
