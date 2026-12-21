
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# Create output folder if it does not exist
Path("output").mkdir(exist_ok=True)

# Load cleaned dataset
df = pd.read_csv("output/retail_sales_cleaned.csv")

# --------------------------------
# GENDER ANALYSIS
# --------------------------------

gender_counts = df["Gender"].value_counts()

gender_results = pd.DataFrame({
    "Customer Count": gender_counts,
    "Percentage": (gender_counts / len(df) * 100).round(2)
})

print("\nGENDER ANALYSIS")
print(gender_results)

gender_results.to_csv("output/gender_analysis.csv")

# Gender chart
plt.figure(figsize=(7, 5))
gender_counts.plot(kind="bar")

plt.title("Customer Distribution by Gender")
plt.xlabel("Gender")
plt.ylabel("Number of Customers")
plt.xticks(rotation=0)
plt.tight_layout()

plt.savefig("output/gender_analysis.png")
# plt.show()  # Disabled for terminal execution
plt.close()

# --------------------------------
# AGE GROUP ANALYSIS
# --------------------------------

bins = [0, 25, 35, 45, 55, float("inf")]
labels = ["18-25", "26-35", "36-45", "46-55", "56+"]

df["Age Group"] = pd.cut(
    df["Age"],
    bins=bins,
    labels=labels,
    include_lowest=True
)

age_counts = df["Age Group"].value_counts().sort_index()

print("\nAGE GROUP ANALYSIS")
print(age_counts)

age_counts.to_csv("output/age_group_analysis.csv")

# Age group chart
plt.figure(figsize=(8, 5))
age_counts.plot(kind="bar")

plt.title("Customer Distribution by Age Group")
plt.xlabel("Age Group")
plt.ylabel("Number of Customers")
plt.xticks(rotation=0)
plt.tight_layout()

plt.savefig("output/age_group_analysis.png")
# plt.show()  # Disabled for terminal execution
plt.close()

print("\nCustomer analysis completed successfully!")
