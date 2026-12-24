import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import joblib

from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from xgboost import XGBClassifier
from imblearn.over_sampling import SMOTE
from imblearn.pipeline import Pipeline as ImbPipeline

from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    average_precision_score,
    classification_report,
    confusion_matrix
)

project = Path(r"D:\OIBSIP\Fraud-Detection")

dataset_path = project / "dataset" / "creditcard-cleaned-full.csv"
models_dir = project / "models"
reports_dir = project / "reports"
figures_dir = project / "outputs" / "figures"

df = pd.read_csv(dataset_path)

X = df.drop(columns=["Class"])
y = df["Class"].astype(int)

X_train, X_test, y_train, y_test = train_test_split(
    X, y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

scale_pos_weight = (
    (y_train == 0).sum() / (y_train == 1).sum()
)

models = {
    "Logistic Regression SMOTE": ImbPipeline([
        ("scaler", StandardScaler()),
        ("smote", SMOTE(random_state=42, k_neighbors=5)),
        ("classifier", LogisticRegression(max_iter=1000))
    ]),

    "Decision Tree Class Weight": DecisionTreeClassifier(
        class_weight="balanced",
        max_depth=8,
        min_samples_leaf=2,
        random_state=42
    ),

    "Random Forest Class Weight": RandomForestClassifier(
        n_estimators=150,
        class_weight="balanced_subsample",
        min_samples_leaf=2,
        random_state=42,
        n_jobs=-1
    ),

    "XGBoost Scale Weight": XGBClassifier(
        n_estimators=200,
        max_depth=5,
        learning_rate=0.05,
        subsample=0.8,
        colsample_bytree=0.8,
        scale_pos_weight=scale_pos_weight,
        eval_metric="aucpr",
        tree_method="hist",
        random_state=42,
        n_jobs=-1
    )
}

file_names = {
    "Logistic Regression SMOTE": "logistic_regression_smote.joblib",
    "Decision Tree Class Weight": "decision_tree_model.joblib",
    "Random Forest Class Weight": "random_forest_model.joblib",
    "XGBoost Scale Weight": "xgboost_model.joblib"
}

results = []

print("FRAUD DETECTION MODEL TRAINING STARTED")
print("TRAINING RECORDS:", len(X_train))
print("TESTING RECORDS:", len(X_test))
print("XGBOOST SCALE POSITIVE WEIGHT:", round(scale_pos_weight, 2))

for name, model in models.items():

    print("\n" + "=" * 50)
    print("TRAINING:", name, flush=True)

    model.fit(X_train, y_train)

    predictions = model.predict(X_test)
    probabilities = model.predict_proba(X_test)[:, 1]

    metrics = {
        "model": name,
        "accuracy": accuracy_score(y_test, predictions),
        "balanced_accuracy": balanced_accuracy_score(y_test, predictions),
        "precision": precision_score(y_test, predictions, zero_division=0),
        "recall": recall_score(y_test, predictions, zero_division=0),
        "f1_score": f1_score(y_test, predictions, zero_division=0),
        "roc_auc": roc_auc_score(y_test, probabilities),
        "pr_auc": average_precision_score(y_test, probabilities)
    }

    results.append(metrics)

    joblib.dump(
        model,
        models_dir / file_names[name],
        compress=3
    )

    safe_name = name.lower().replace(" ", "_")

    report = classification_report(
        y_test,
        predictions,
        labels=[0, 1],
        target_names=["Normal", "Fraud"],
        output_dict=True,
        zero_division=0
    )

    pd.DataFrame(report).T.to_csv(
        reports_dir / f"{safe_name}_report.csv"
    )

    cm = confusion_matrix(y_test, predictions, labels=[0, 1])

    pd.DataFrame(
        cm,
        index=["Actual_Normal", "Actual_Fraud"],
        columns=["Predicted_Normal", "Predicted_Fraud"]
    ).to_csv(
        reports_dir / f"{safe_name}_confusion_matrix.csv"
    )

    plt.figure(figsize=(7, 5))
    sns.heatmap(
        cm,
        annot=True,
        fmt="d",
        cmap="Blues",
        xticklabels=["Normal", "Fraud"],
        yticklabels=["Normal", "Fraud"]
    )

    plt.title(name + " - Confusion Matrix")
    plt.xlabel("Predicted Class")
    plt.ylabel("Actual Class")
    plt.tight_layout()

    plt.savefig(
        figures_dir / f"{safe_name}_confusion_matrix.png",
        dpi=150
    )
    plt.close()

    print("ACCURACY:", round(metrics["accuracy"], 4))
    print("PRECISION:", round(metrics["precision"], 4))
    print("RECALL:", round(metrics["recall"], 4))
    print("F1 SCORE:", round(metrics["f1_score"], 4))
    print("ROC AUC:", round(metrics["roc_auc"], 4))
    print("PR AUC:", round(metrics["pr_auc"], 4))
    print("MODEL SAVED SUCCESSFULLY")

comparison = pd.DataFrame(results)
comparison = comparison.sort_values("pr_auc", ascending=False)

comparison.to_csv(
    reports_dir / "fraud_model_comparison.csv",
    index=False
)

plt.figure(figsize=(11, 6))
sns.barplot(data=comparison, x="model", y="pr_auc")
plt.title("Fraud Detection Model Comparison - PR AUC")
plt.xlabel("Machine Learning Model")
plt.ylabel("PR-AUC")
plt.xticks(rotation=15, ha="right")
plt.tight_layout()

plt.savefig(
    figures_dir / "fraud_model_comparison_pr_auc.png",
    dpi=150
)
plt.close()

print("\nFINAL MODEL COMPARISON")
print(comparison.round(4).to_string(index=False))

print("\nBEST MODEL:", comparison.iloc[0]["model"])
print("\nALL FOUR MODELS TRAINED SUCCESSFULLY")

