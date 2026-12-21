
import pandas as pd
from pathlib import Path

# Create output folder
Path("output").mkdir(exist_ok=True)

# Load cleaned dataset
df = pd.read_csv("output/retail_sales_cleaned.csv")

# Convert date column
df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
df = df.dropna(subset=["Date"])

# --------------------------------
# GENERAL BUSINESS SUMMARY
# --------------------------------

total_transactions = len(df)
total_revenue = df["Total Amount"].sum()
average_transaction = df["Total Amount"].mean()

# --------------------------------
# CATEGORY ANALYSIS
# --------------------------------

category_sales = (
    df.groupby("Product Category")["Total Amount"]
    .sum()
    .sort_values(ascending=False)
)

best_category = category_sales.idxmax()
lowest_category = category_sales.idxmin()

# --------------------------------
# MONTHLY SALES ANALYSIS
# --------------------------------

monthly_sales = (
    df.groupby(df["Date"].dt.to_period("M"))["Total Amount"]
    .sum()
)

best_month = str(monthly_sales.idxmax())
lowest_month = str(monthly_sales.idxmin())

# --------------------------------
# CUSTOMER ANALYSIS
# --------------------------------

gender_counts = df["Gender"].value_counts()
top_gender = gender_counts.idxmax()

bins = [0, 25, 35, 45, 55, float("inf")]
labels = ["18-25", "26-35", "36-45", "46-55", "56+"]

df["Age Group"] = pd.cut(
    df["Age"],
    bins=bins,
    labels=labels,
    include_lowest=True
)

age_counts = df["Age Group"].value_counts()
top_age_group = age_counts.idxmax()

# --------------------------------
# PRINT BUSINESS INSIGHTS
# --------------------------------

print("\n========== BUSINESS INSIGHTS ==========")

print("Total Transactions:", total_transactions)
print("Total Revenue:", total_revenue)
print("Average Transaction Amount:", round(average_transaction, 2))

print("\nBEST PERFORMING CATEGORY:")
print(best_category, "-", category_sales.max())

print("\nLOWEST REVENUE CATEGORY:")
print(lowest_category, "-", category_sales.min())

print("\nHIGHEST SALES MONTH:")
print(best_month, "-", monthly_sales.max())

print("\nLOWEST SALES MONTH:")
print(lowest_month, "-", monthly_sales.min())

print("\nCUSTOMER INSIGHTS:")
print("Most common Gender:", top_gender)
print("Most common Age Group:", top_age_group)

# --------------------------------
# BUSINESS RECOMMENDATIONS
# --------------------------------

recommendations = [
    f"1. Maintain sufficient inventory for {best_category}, "
    "the highest revenue-generating category.",

    f"2. Review pricing, product demand and promotions for "
    f"{lowest_category}, the lowest revenue-generating category.",

    f"3. Study the sales pattern in {best_month} and plan "
    "inventory and marketing campaigns around high-demand periods.",

    f"4. Investigate the reasons for lower sales in {lowest_month} "
    "and test suitable promotional campaigns.",

    f"5. Use customer segments such as {top_gender} customers "
    f"and the {top_age_group} age group to design and test "
    "relevant marketing campaigns."
]

print("\n========== BUSINESS RECOMMENDATIONS ==========")

for recommendation in recommendations:
    print(recommendation)

# --------------------------------
# SAVE BUSINESS INSIGHTS
# --------------------------------

summary = pd.DataFrame({
    "Metric": [
        "Total Transactions",
        "Total Revenue",
        "Average Transaction Amount",
        "Best Performing Category",
        "Lowest Revenue Category",
        "Highest Sales Month",
        "Lowest Sales Month",
        "Most Common Gender",
        "Most Common Age Group"
    ],
    "Value": [
        total_transactions,
        total_revenue,
        round(average_transaction, 2),
        best_category,
        lowest_category,
        best_month,
        lowest_month,
        top_gender,
        str(top_age_group)
    ]
})

summary.to_csv("output/business_insights.csv", index=False)

recommendation_df = pd.DataFrame({
    "Recommendation": recommendations
})

recommendation_df.to_csv(
    "output/business_recommendations.csv",
    index=False
)

# Save complete text report
with open(
    "output/business_insights_report.txt",
    "w",
    encoding="utf-8"
) as file:

    file.write("RETAIL SALES BUSINESS INSIGHTS\n\n")

    file.write(summary.to_string(index=False))

    file.write("\n\nBUSINESS RECOMMENDATIONS\n\n")

    for recommendation in recommendations:
        file.write(recommendation + "\n")

print("\nBusiness insights and recommendations saved successfully!")
monthly_sales = (
    df.groupby(df["Date"].dt.to_period("M"))["Total Amount"]
    .sum()
)

best_month = str(monthly_sales.idxmax())
lowest_month = str(monthly_sales.idxmin())

# Monthly sales analysis
monthly_sales = (
    df.groupby(df["Date"].dt.to_period("M"))["Total Amount"]
    .sum()
)

# Identify complete months only
first_date = df["Date"].min().normalize()
last_date = df["Date"].max().normalize()

complete_months = [
    month for month in monthly_sales.index
    if month.start_time >= first_date
    and month.end_time.normalize() <= last_date
]

complete_monthly_sales = monthly_sales.loc[complete_months]

best_month = str(complete_monthly_sales.idxmax())
lowest_month = str(complete_monthly_sales.idxmin())

best_month_sales = complete_monthly_sales.max()
lowest_month_sales = complete_monthly_sales.min()

# Monthly sales analysis
monthly_sales = (
    df.groupby(df["Date"].dt.to_period("M"))["Total Amount"]
    .sum()
)

# Identify complete months only
first_date = df["Date"].min().normalize()
last_date = df["Date"].max().normalize()

complete_months = [
    month for month in monthly_sales.index
    if month.start_time >= first_date
    and month.end_time.normalize() <= last_date
]

complete_monthly_sales = monthly_sales.loc[complete_months]

best_month = str(complete_monthly_sales.idxmax())
lowest_month = str(complete_monthly_sales.idxmin())

best_month_sales = complete_monthly_sales.max()
lowest_month_sales = complete_monthly_sales.min()
print(best_month, "-", monthly_sales.max())
print(lowest_month, "-", monthly_sales.min())
print(best_month, "-", best_month_sales)
print(lowest_month, "-", lowest_month_sales)
monthly_sales = (
    df.groupby(df["Date"].dt.to_period("M"))["Total Amount"]
    .sum()
)

best_month = str(monthly_sales.idxmax())
lowest_month = str(monthly_sales.idxmin())

# Monthly sales analysis
monthly_sales = (
    df.groupby(df["Date"].dt.to_period("M"))["Total Amount"]
    .sum()
)

# Identify complete months only
first_date = df["Date"].min().normalize()
last_date = df["Date"].max().normalize()

complete_months = [
    month for month in monthly_sales.index
    if month.start_time >= first_date
    and month.end_time.normalize() <= last_date
]

complete_monthly_sales = monthly_sales.loc[complete_months]

best_month = str(complete_monthly_sales.idxmax())
lowest_month = str(complete_monthly_sales.idxmin())

best_month_sales = complete_monthly_sales.max()
lowest_month_sales = complete_monthly_sales.min()
print("\nHIGHEST SALES MONTH:")
print(best_month, "-", best_month_sales)

print("\nLOWEST SALES MONTH:")
print(lowest_month, "-", lowest_month_sales)


import pandas as pd
from pathlib import Path

# Create output folder
Path("output").mkdir(exist_ok=True)

# Load cleaned dataset
df = pd.read_csv("output/retail_sales_cleaned.csv")

# Convert Date column
df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
df = df.dropna(subset=["Date"])

# Basic business summary
total_transactions = len(df)
total_revenue = df["Total Amount"].sum()
average_transaction = df["Total Amount"].mean()

# Category analysis
category_sales = (
    df.groupby("Product Category")["Total Amount"]
    .sum()
    .sort_values(ascending=False)
)

best_category = category_sales.idxmax()
lowest_category = category_sales.idxmin()

# Monthly sales analysis
monthly_sales = (
    df.groupby(df["Date"].dt.to_period("M"))["Total Amount"]
    .sum()
)

# Identify complete months only
first_date = df["Date"].min().normalize()
last_date = df["Date"].max().normalize()

complete_months = [
    month for month in monthly_sales.index
    if month.start_time.normalize() >= first_date
    and month.end_time.normalize() <= last_date
]

complete_monthly_sales = monthly_sales.loc[complete_months]

best_month = str(complete_monthly_sales.idxmax())
lowest_month = str(complete_monthly_sales.idxmin())

best_month_sales = int(complete_monthly_sales.max())
lowest_month_sales = int(complete_monthly_sales.min())

# Gender analysis
gender_counts = df["Gender"].value_counts()
top_gender = gender_counts.idxmax()

# Age group analysis
bins = [0, 25, 35, 45, 55, float("inf")]
labels = ["18-25", "26-35", "36-45", "46-55", "56+"]

df["Age Group"] = pd.cut(
    df["Age"],
    bins=bins,
    labels=labels,
    include_lowest=True
)

age_counts = df["Age Group"].value_counts().sort_index()
top_age_group = age_counts.idxmax()

# Display business insights
print("\n========== BUSINESS INSIGHTS ==========")

print("Total Transactions:", total_transactions)
print("Total Revenue:", total_revenue)
print("Average Transaction Amount:", round(average_transaction, 2))

print("\nBEST PERFORMING CATEGORY:")
print(best_category, "-", category_sales.max())

print("\nLOWEST REVENUE CATEGORY:")
print(lowest_category, "-", category_sales.min())

print("\nHIGHEST SALES MONTH (FULL MONTHS):")
print(best_month, "-", best_month_sales)

print("\nLOWEST SALES MONTH (FULL MONTHS):")
print(lowest_month, "-", lowest_month_sales)

print("\nCUSTOMER INSIGHTS:")
print("Most Common Gender:", top_gender)
print("Most Common Age Group:", top_age_group)

print("\nNOTE: January 2024 is excluded from monthly comparison.")
print("Only January 1, 2024 records are available.")

# Business recommendations
recommendations = [
    f"1. Maintain sufficient inventory for {best_category}, "
    "the highest revenue-generating category.",

    f"2. Review demand, pricing and promotions for "
    f"{lowest_category}, the lowest revenue-generating category.",

    f"3. Study the sales pattern in {best_month} "
    "to plan future marketing campaigns.",

    f"4. Investigate lower sales during {lowest_month} "
    "and test suitable promotional campaigns.",

    f"5. Study the purchasing patterns of {top_gender} customers "
    f"and the {top_age_group} age group."
]

print("\n========== BUSINESS RECOMMENDATIONS ==========")

for item in recommendations:
    print(item)

# Prepare summary table
summary = pd.DataFrame({
    "Metric": [
        "Total Transactions",
        "Total Revenue",
        "Average Transaction Amount",
        "Best Performing Category",
        "Lowest Revenue Category",
        "Highest Sales Month",
        "Highest Monthly Sales",
        "Lowest Sales Month",
        "Lowest Monthly Sales",
        "Most Common Gender",
        "Most Common Age Group"
    ],
    "Value": [
        total_transactions,
        total_revenue,
        round(average_transaction, 2),
        best_category,
        lowest_category,
        best_month,
        best_month_sales,
        lowest_month,
        lowest_month_sales,
        top_gender,
        str(top_age_group)
    ]
})

# Save summary CSV
summary.to_csv("output/business_insights.csv", index=False)

# Save recommendations CSV
pd.DataFrame({
    "Recommendation": recommendations
}).to_csv("output/business_recommendations.csv", index=False)

# Save complete text report
with open(
    "output/business_insights_report.txt",
    "w",
    encoding="utf-8"
) as file:

    file.write("RETAIL SALES BUSINESS INSIGHTS\n\n")
    file.write(summary.to_string(index=False))

    file.write(
        "\n\nNOTE: January 2024 is excluded because "
        "only January 1 records are available.\n"
    )

    file.write("\nBUSINESS RECOMMENDATIONS\n\n")

    for item in recommendations:
        file.write(item + "\n")

print("\nBusiness insights and recommendations saved successfully!")

import pandas as pd
from pathlib import Path

Path("output").mkdir(exist_ok=True)

# Load cleaned dataset
df = pd.read_csv("output/retail_sales_cleaned.csv")
df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
df = df.dropna(subset=["Date"])

# General summary
total_transactions = len(df)
total_revenue = df["Total Amount"].sum()
average_transaction = df["Total Amount"].mean()

# Product category analysis
category_sales = (
    df.groupby("Product Category")["Total Amount"]
    .sum()
    .sort_values(ascending=False)
)

best_category = category_sales.idxmax()
lowest_category = category_sales.idxmin()

# Monthly sales analysis
monthly_sales = (
    df.groupby(df["Date"].dt.to_period("M"))["Total Amount"]
    .sum()
)

first_date = df["Date"].min().normalize()
last_date = df["Date"].max().normalize()

complete_months = [
    month for month in monthly_sales.index
    if month.start_time.normalize() >= first_date
    and month.end_time.normalize() <= last_date
]

complete_monthly_sales = monthly_sales.loc[complete_months]

best_month = str(complete_monthly_sales.idxmax())
lowest_month = str(complete_monthly_sales.idxmin())

best_month_sales = int(complete_monthly_sales.max())
lowest_month_sales = int(complete_monthly_sales.min())

# Gender analysis
top_gender = df["Gender"].value_counts().idxmax()

# Age group analysis
bins = [0, 25, 35, 45, 55, float("inf")]
labels = ["18-25", "26-35", "36-45", "46-55", "56+"]

df["Age Group"] = pd.cut(
    df["Age"],
    bins=bins,
    labels=labels,
    include_lowest=True
)

top_age_group = df["Age Group"].value_counts().idxmax()

# Business recommendations
recommendations = [
    f"1. Maintain sufficient inventory for {best_category}.",
    f"2. Review pricing, demand and promotions for {lowest_category}.",
    f"3. Study sales patterns in {best_month} for future campaigns.",
    f"4. Investigate lower sales during {lowest_month}.",
    f"5. Study purchasing patterns of {top_gender} customers "
    f"and the {top_age_group} age group."
]

# Display results
print("\n========== BUSINESS INSIGHTS ==========")
print("Total Transactions:", total_transactions)
print("Total Revenue:", total_revenue)
print("Average Transaction Amount:", round(average_transaction, 2))

print("\nBest Performing Category:", best_category)
print("Lowest Revenue Category:", lowest_category)

print("\nHighest Sales Month:", best_month, "-", best_month_sales)
print("Lowest Complete Sales Month:", lowest_month, "-", lowest_month_sales)

print("\nMost Common Gender:", top_gender)
print("Most Common Age Group:", top_age_group)

print("\nNOTE: January 2024 is excluded because only January 1 records are available.")

print("\n========== BUSINESS RECOMMENDATIONS ==========")
for item in recommendations:
    print(item)

# Save summary
summary = pd.DataFrame({
    "Metric": [
        "Total Transactions",
        "Total Revenue",
        "Average Transaction Amount",
        "Best Performing Category",
        "Lowest Revenue Category",
        "Highest Sales Month",
        "Highest Monthly Sales",
        "Lowest Complete Sales Month",
        "Lowest Monthly Sales",
        "Most Common Gender",
        "Most Common Age Group"
    ],
    "Value": [
        total_transactions,
        total_revenue,
        round(average_transaction, 2),
        best_category,
        lowest_category,
        best_month,
        best_month_sales,
        lowest_month,
        lowest_month_sales,
        top_gender,
        str(top_age_group)
    ]
})

summary.to_csv("output/business_insights.csv", index=False)

pd.DataFrame({
    "Recommendation": recommendations
}).to_csv("output/business_recommendations.csv", index=False)

# Save text report
with open(
    "output/business_insights_report.txt",
    "w",
    encoding="utf-8"
) as file:
    file.write("RETAIL SALES BUSINESS INSIGHTS\n\n")
    file.write(summary.to_string(index=False))
    file.write(
        "\n\nNOTE: January 2024 is excluded because "
        "only January 1 records are available.\n"
    )
    file.write("\nBUSINESS RECOMMENDATIONS\n\n")

    for item in recommendations:
        file.write(item + "\n")

print("\nBusiness insights and recommendations saved successfully!")
