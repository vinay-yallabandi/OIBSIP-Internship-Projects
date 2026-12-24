# Credit Card Fraud Detection Using Machine Learning

## 1. Project Overview

This project detects fraudulent credit card transactions using Machine Learning.

The objective is to distinguish legitimate transactions from fraudulent transactions using classification algorithms.

## 2. Dataset Information

Source: Zenodo Credit Card Fraud Detection Dataset
https://zenodo.org/records/7395559

Original Transactions: 284,807
Cleaned Transactions: 283,726
Normal Transactions: 283,253
Fraud Transactions: 473
Features: 30
Target: Class

Missing Values: 0
Remaining Duplicates: 0

## 3. Technologies Used

- Python 3.13
- Pandas
- NumPy
- Matplotlib
- Seaborn
- Scikit-learn
- Imbalanced-learn
- XGBoost
- Joblib

## 4. Data Preprocessing

- Loaded the original credit card transaction dataset.
- Analyzed missing values and duplicate records.
- Removed 1,081 duplicate transactions.
- Created a cleaned dataset.
- Applied stratified 80:20 train-test splitting.
- Used SMOTE only on training data.
- Used class weights for selected algorithms.
- Used scale_pos_weight for XGBoost.

## 5. Machine Learning Models

1. Logistic Regression with SMOTE
2. Decision Tree with Class Weights
3. Random Forest with Class Weights
4. XGBoost with Scale Positive Weight

## 6. Model Performance

| Model | Accuracy | Precision | Recall | F1 Score | ROC-AUC | PR-AUC |
|---|---:|---:|---:|---:|---:|---:|
| Random Forest | 99.95% | 95.83% | 72.63% | 0.8263 | 0.9389 | 0.8105 |
| XGBoost | 99.91% | 69.09% | 80.00% | 0.7415 | 0.9762 | 0.8081 |
| Logistic Regression | 97.37% | 5.30% | 87.37% | 0.1000 | 0.9626 | 0.6750 |
| Decision Tree | 99.15% | 14.05% | 80.00% | 0.2390 | 0.9074 | 0.4925 |

Random Forest achieved the highest Precision, F1 Score and PR-AUC.

XGBoost achieved the highest ROC-AUC and higher fraud Recall than Random Forest.

## 7. Evaluation Metrics

- Accuracy
- Precision
- Recall
- F1 Score
- Balanced Accuracy
- ROC-AUC
- PR-AUC
- Confusion Matrix

## 8. Visualizations

The project includes:
- Fraud vs Normal Distribution
- Transaction Amount Distribution
- Amount Comparison
- Transaction Time Distribution
- Feature Correlation Heatmap
- Four Confusion Matrices
- F1 Score Comparison
- ROC-AUC Comparison
- ROC Curve
- Precision-Recall Curve

## 9. Project Structure

- dataset/ - Original and cleaned datasets
- models/ - Four trained machine learning models
- notebooks/ - Jupyter notebooks
- outputs/figures/ - Data analysis and model charts
- reports/ - Analysis and evaluation reports
- train_fraud_models.py - Model training script
- README.md - Project documentation
- requirements.txt - Python dependencies

## 10. Installation

Install the required libraries:

pip install -r requirements.txt

Run the training script:

python train_fraud_models.py

## 11. Dataset Download

Download the original credit card dataset from:

https://zenodo.org/records/7395559

Place the downloaded CSV file inside the dataset folder.

The large original and cleaned dataset files are not included in the GitHub repository.

## 12. Conclusion

Four Machine Learning models were trained and evaluated.

Random Forest achieved the highest PR-AUC and F1 Score, while XGBoost achieved higher fraud Recall and ROC-AUC.

This project demonstrates data preprocessing, exploratory data analysis, imbalanced data handling, classification, model evaluation and prediction using Python.
