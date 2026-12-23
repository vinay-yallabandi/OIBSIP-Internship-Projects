from pathlib import Path
import pandas as pd
import numpy as np

from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score

BASE = Path(__file__).resolve().parents[1]

INPUT = BASE / "outputs" / "rfm_customer_metrics.csv"
CUSTOMER_OUTPUT = BASE / "outputs" / "customer_segments.csv"
SUMMARY_OUTPUT = BASE / "outputs" / "cluster_summary.csv"
METRICS_OUTPUT = BASE / "outputs" / "kmeans_metrics.csv"

print("CUSTOMER SEGMENTATION - K-MEANS")
print("-" * 50)

rfm = pd.read_csv(INPUT)

features = rfm[["Recency", "Frequency", "Monetary"]]

if rfm["CustomerID"].duplicated().any():
    raise ValueError("Duplicate customers found.")

if features.isna().any().any() or (features < 0).any().any():
    raise ValueError("Invalid RFM values found.")

# Log transformation and standardization
X_log = np.log1p(features)
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X_log)

results = []
best_score = -1
best_model = None
best_labels = None
best_k = None

# Test cluster counts from 2 to 6
for k in range(2, 7):
    model = KMeans(
        n_clusters=k,
        random_state=42,
        n_init=20
    )

    labels = model.fit_predict(X_scaled)

    score = silhouette_score(
        X_scaled,
        labels,
        sample_size=min(2000, len(rfm)),
        random_state=42
    )

    results.append({
        "Clusters": k,
        "Inertia": model.inertia_,
        "SilhouetteScore": score
    })

    print(f"K = {k} | Silhouette Score = {score:.4f}")

    if score > best_score:
        best_score = score
        best_labels = labels
        best_k = k
        best_model = model

# Save customer segments
rfm["Segment"] = best_labels
rfm.to_csv(CUSTOMER_OUTPUT, index=False, encoding="utf-8-sig")

# Create cluster summary
summary = rfm.groupby("Segment").agg(
    CustomerCount=("CustomerID", "nunique"),
    AvgRecency=("Recency", "mean"),
    AvgFrequency=("Frequency", "mean"),
    AvgMonetary=("Monetary", "mean"),
    MedianMonetary=("Monetary", "median")
).reset_index()

summary["CustomerSharePct"] = (
    summary["CustomerCount"] / len(rfm) * 100
).round(2)

summary = summary.round(2)
summary.to_csv(SUMMARY_OUTPUT, index=False, encoding="utf-8-sig")

pd.DataFrame(results).to_csv(METRICS_OUTPUT, index=False)

print("-" * 50)
print("K-MEANS SEGMENTATION COMPLETED")
print("Total Customers:", len(rfm))
print("Selected Clusters:", best_k)
print("Best Silhouette Score:", round(best_score, 4))
print("\nCLUSTER SUMMARY")
print(summary.to_string(index=False))

print("\nSaved Files:")
print(CUSTOMER_OUTPUT)
print(SUMMARY_OUTPUT)
print(METRICS_OUTPUT)
