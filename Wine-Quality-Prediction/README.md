# Wine Quality Prediction Using Machine Learning

## Project Overview
This project predicts wine quality using physicochemical properties of red and white wine samples.

## Machine Learning Algorithms
1. Random Forest Classifier
2. Stochastic Gradient Descent (SGD) Classifier
3. Support Vector Classifier (SVC)

## Dataset
Source: UCI Machine Learning Repository
https://archive.ics.uci.edu/dataset/186/wine+quality

- Red Wine Records: 1,599
- White Wine Records: 4,898
- Original Records: 6,497
- Duplicate Records Removed: 1,177
- Cleaned Records: 5,320
- Missing Values: 0
- Target Column: quality

## Technologies Used
- Python 3.13
- Pandas
- NumPy
- Matplotlib
- Seaborn
- Scikit-learn
- Joblib

## Data Preprocessing
- Combined Red and White Wine datasets.
- Added wine_type feature.
- Removed duplicate records.
- Applied StandardScaler to numerical features.
- Applied OneHotEncoder to categorical features.
- Used stratified 80:20 train-test split.
- Applied class weights to handle class imbalance.

## Model Performance

| Model | Accuracy | Balanced Accuracy | Macro F1 |
|---|---:|---:|---:|
| Random Forest | 57.05% | 24.94% | 0.2603 |
| SGD Classifier | 43.89% | 28.08% | 0.2542 |
| SVC | 42.48% | 36.82% | 0.2755 |

SVC achieved the highest Macro F1 score.
Random Forest achieved the highest overall accuracy.

## Project Structure

- dataset/ - Original and cleaned datasets
- notebooks/ - Jupyter notebooks
- outputs/figures/ - EDA and model charts
- reports/ - Analysis and evaluation reports
- models/ - Saved machine learning models
- train_models.py - Model training script
- README.md - Project documentation
- requirements.txt - Python dependencies

## How to Run

Install dependencies:

pip install -r requirements.txt

Train the models:

python train_models.py

## Important Limitation
The quality classes are imbalanced. Quality 9 has only five records in the cleaned dataset. Therefore, predictions for rare classes should be interpreted carefully.

## Conclusion
Three machine learning classification models were trained and evaluated. SVC achieved the highest Macro F1 score, while Random Forest achieved the highest overall accuracy.

## Dataset Attribution
Cortez et al., Wine Quality Dataset, UCI Machine Learning Repository.
