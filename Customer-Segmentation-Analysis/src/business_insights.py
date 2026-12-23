from pathlib import Path
import pandas as pd

BASE = Path(__file__).resolve().parents[1]

CUSTOMERS = BASE / "outputs" / "customer_segments.csv"
SUMMARY = BASE / "outputs" / "cluster_summary.csv"

LABELED = BASE / "outputs" / "customer_segments_labeled.csv"
INSIGHTS = BASE / "outputs" / "segment_insights.csv"
REPORT = BASE / "reports" / "business_insights.txt"

customers = pd.read_csv(CUSTOMERS)
summary = pd.read_csv(SUMMARY)

# Identify the most active, high-value cluster
active_cluster = summary.sort_values(
    ["AvgRecency", "AvgMonetary"],
    ascending=[True, False]
).iloc[0]["Segment"]

summary["SegmentName"] = summary["Segment"].apply(
    lambda x: (
        "High-Value Active Customers"
        if x == active_cluster
        else "Low-Engagement Customers"
    )
)

summary["Recommendation"] = summary["SegmentName"].map({
    "High-Value Active Customers":
        "Offer loyalty rewards, VIP benefits and personalized offers.",
    "Low-Engagement Customers":
        "Use re-engagement campaigns, product recommendations and targeted discounts."
})

# Add segment names to individual customers
customers = customers.merge(
    summary[["Segment", "SegmentName"]],
    on="Segment",
    how="left",
    validate="many_to_one"
)

customers.to_csv(LABELED, index=False, encoding="utf-8-sig")
summary.to_csv(INSIGHTS, index=False, encoding="utf-8-sig")

# Create readable business report
lines = [
    "CUSTOMER SEGMENTATION - BUSINESS INSIGHTS",
    "=" * 55,
    "",
    f"Total customers analyzed: {customers['CustomerID'].nunique()}",
    f"Number of clusters: {summary['Segment'].nunique()}",
    ""
]

for _, row in summary.iterrows():
    lines.extend([
        f"SEGMENT: {row['SegmentName']}",
        f"Customers: {int(row['CustomerCount'])}",
        f"Customer share: {row['CustomerSharePct']}%",
        f"Average Recency: {row['AvgRecency']} days",
        f"Average Frequency: {row['AvgFrequency']}",
        f"Average Monetary: {row['AvgMonetary']}",
        f"Recommendation: {row['Recommendation']}",
        "-" * 55,
        ""
    ])

REPORT.write_text("\n".join(lines), encoding="utf-8")

print("BUSINESS INSIGHTS CREATED SUCCESSFULLY")
print("\nCustomer Segments:")
print(summary.to_string(index=False))

print("\nSaved Files:")
print(LABELED)
print(INSIGHTS)
print(REPORT)
