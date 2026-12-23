import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import joblib

from pathlib import Path
from sklearn.base import clone
from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.pipeline import Pipeline

from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import SGDClassifier
from sklearn.svm import SVC

from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    precision_recall_fscore_support,
    classification_report,
    confusion_matrix
)

project = Path(__file__).resolve().parent
dataset = project / "dataset" / "winequality-cleaned.csv"
models_dir = project / "models"
reports_dir = project / "reports"
figures_dir = project / "outputs" / "figures"

df = pd.read_csv(dataset)

X = df.drop(columns=["quality"])
y = df["quality"]

numeric_features = X.select_dtypes(include="number").columns.tolist()
categorical_features = X.select_dtypes(exclude="number").columns.tolist()

preprocessor = ColumnTransformer([
    ("numeric", StandardScaler(), numeric_features),
    ("categorical", OneHotEncoder(handle_unknown="ignore"), categorical_features)
])

labels = sorted(y.unique())

X_train, X_test, y_train, y_test = train_test_split(
    X, y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

models = {
    "Random Forest": RandomForestClassifier(
        n_estimators=300,
        class_weight="balanced_subsample",
        random_state=42,
        n_jobs=-1
    ),

    "SGD Classifier": SGDClassifier(
        loss="log_loss",
        class_weight="balanced",
        max_iter=3000,
        tol=0.001,
        random_state=42
    ),

    "SVC": SVC(
        kernel="rbf",
        class_weight="balanced",
        random_state=42
    )
}

file_names = {
    "Random Forest": "random_forest_model.joblib",
    "SGD Classifier": "sgd_classifier_model.joblib",
    "SVC": "svc_model.joblib"
}

results = []

print("WINE QUALITY MODEL TRAINING STARTED")
print("Training records:", len(X_train))
print("Testing records:", len(X_test))
print("Quality classes:", labels)

for name, estimator in models.items():

    print("\nTraining:", name)

    pipeline = Pipeline([
        ("preprocessor", clone(preprocessor)),
        ("model", estimator)
    ])

    pipeline.fit(X_train, y_train)

    predictions = pipeline.predict(X_test)

    accuracy = accuracy_score(y_test, predictions)
    balanced_acc = balanced_accuracy_score(y_test, predictions)

    precision, recall, macro_f1, _ = precision_recall_fscore_support(
        y_test,
        predictions,
        labels=labels,
        average="macro",
        zero_division=0
    )

    _, _, weighted_f1, _ = precision_recall_fscore_support(
        y_test,
        predictions,
        average="weighted",
        zero_division=0
    )

    results.append({
        "model": name,
        "accuracy": accuracy,
        "balanced_accuracy": balanced_acc,
        "macro_precision": precision,
        "macro_recall": recall,
        "macro_f1": macro_f1,
        "weighted_f1": weighted_f1
    })

    joblib.dump(pipeline, models_dir / file_names[name])

    report = classification_report(
        y_test,
        predictions,
        labels=labels,
        output_dict=True,
        zero_division=0
    )

    pd.DataFrame(report).T.to_csv(
        reports_dir / (name.lower().replace(" ", "_") + "_report.csv")
    )

    cm = confusion_matrix(y_test, predictions, labels=labels)

    pd.DataFrame(
        cm,
        index=labels,
        columns=labels
    ).to_csv(
        reports_dir / (name.lower().replace(" ", "_") + "_confusion_matrix.csv")
    )

    plt.figure(figsize=(8, 6))
    sns.heatmap(
        cm,
        annot=True,
        fmt="d",
        cmap="Blues",
        xticklabels=labels,
        yticklabels=labels
    )
    plt.title(name + " - Confusion Matrix")
    plt.xlabel("Predicted Quality")
    plt.ylabel("Actual Quality")
    plt.tight_layout()

    plt.savefig(
        figures_dir / (name.lower().replace(" ", "_") + "_confusion_matrix.png"),
        dpi=150
    )
    plt.close()

    print("Accuracy:", round(accuracy, 4))
    print("Balanced Accuracy:", round(balanced_acc, 4))
    print("Macro F1:", round(macro_f1, 4))
    print("Model Saved Successfully")

results_df = pd.DataFrame(results)
results_df = results_df.sort_values("macro_f1", ascending=False)

results_df.to_csv(
    reports_dir / "model_comparison.csv",
    index=False
)

plt.figure(figsize=(9, 5))
sns.barplot(data=results_df, x="model", y="macro_f1")
plt.title("Wine Quality Model Comparison - Macro F1")
plt.xlabel("Machine Learning Model")
plt.ylabel("Macro F1 Score")
plt.tight_layout()
plt.savefig(figures_dir / "model_comparison_macro_f1.png", dpi=150)
plt.close()

print("\nFINAL MODEL COMPARISON")
print(results_df.round(4).to_string(index=False))

print("\nBEST MODEL:", results_df.iloc[0]["model"])
print("\nALL THREE MODELS TRAINED SUCCESSFULLY")
print("MODELS, REPORTS AND CONFUSION MATRIX CHARTS SAVED")

