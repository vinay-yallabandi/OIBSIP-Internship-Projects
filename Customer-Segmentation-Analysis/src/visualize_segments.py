from pathlib import Path
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE = Path(__file__).resolve().parents[1]

INPUT = BASE / "outputs" / "customer_segments.csv"
METRICS = BASE / "outputs" / "kmeans_metrics.csv"
OUTPUT = BASE / "outputs" / "figures"

OUTPUT.mkdir(parents=True, exist_ok=True)

print("CUSTOMER SEGMENTATION VISUALIZATION")
print("-" * 45)

df = pd.read_csv(INPUT)
metrics = pd.read_csv(METRICS)

required = ["CustomerID", "Segment", "Recency", "Frequency", "Monetary"]

if not all(col in df.columns for col in required):
    raise ValueError("Required columns missing from customer segments.")

# Chart 1: Customer count by cluster
counts = df["Segment"].value_counts().sort_index()

fig, ax = plt.subplots(figsize=(8, 5))
counts.plot(kind="bar", ax=ax)
ax.set_title("Customer Count by Cluster")
ax.set_xlabel("Customer Cluster")
ax.set_ylabel("Number of Customers")
ax.tick_params(axis="x", rotation=0)
ax.grid(axis="y", alpha=0.3)
fig.tight_layout()
fig.savefig(OUTPUT / "cluster_customer_count.png", dpi=150)
plt.close(fig)

# Chart 2: Recency vs Monetary
fig, ax = plt.subplots(figsize=(9, 6))

for cluster, group in df.groupby("Segment"):
    sample = group.sample(
        n=min(1500, len(group)),
        random_state=42
    )
    ax.scatter(
        sample["Recency"],
        sample["Monetary"],
        label=f"Cluster {cluster}",
        alpha=0.5,
        s=15
    )

ax.set_yscale("log")
ax.set_title("Recency vs Monetary by Cluster")
ax.set_xlabel("Recency (Days)")
ax.set_ylabel("Monetary Value (Log Scale)")
ax.legend()
ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig(OUTPUT / "recency_vs_monetary.png", dpi=150)
plt.close(fig)

# Chart 3: Frequency vs Monetary
fig, ax = plt.subplots(figsize=(9, 6))

for cluster, group in df.groupby("Segment"):
    sample = group.sample(
        n=min(1500, len(group)),
        random_state=42
    )
    ax.scatter(
        sample["Frequency"],
        sample["Monetary"],
        label=f"Cluster {cluster}",
        alpha=0.5,
        s=15
    )

ax.set_yscale("log")
ax.set_title("Frequency vs Monetary by Cluster")
ax.set_xlabel("Purchase Frequency")
ax.set_ylabel("Monetary Value (Log Scale)")
ax.legend()
ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig(OUTPUT / "frequency_vs_monetary.png", dpi=150)
plt.close(fig)

# Chart 4: Silhouette score comparison
best = metrics.loc[metrics["SilhouetteScore"].idxmax()]

fig, ax = plt.subplots(figsize=(8, 5))
ax.plot(
    metrics["Clusters"],
    metrics["SilhouetteScore"],
    marker="o"
)
ax.axvline(
    best["Clusters"],
    linestyle="--",
    label=f"Best tested K = {int(best['Clusters'])}"
)
ax.set_title("Silhouette Score Comparison")
ax.set_xlabel("Number of Clusters (K)")
ax.set_ylabel("Silhouette Score")
ax.set_xticks(metrics["Clusters"])
ax.legend()
ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig(OUTPUT / "silhouette_scores.png", dpi=150)
plt.close(fig)

print("VISUALIZATION COMPLETED SUCCESSFULLY")
print("Charts created: 4")
print("Output folder:", OUTPUT)

for file in sorted(OUTPUT.glob("*.png")):
    print("Saved:", file.name)
