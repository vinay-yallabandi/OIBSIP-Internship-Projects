# House Price Prediction Using Linear Regression

## Project Overview
This project predicts house sale prices using Machine Learning and the Ames Housing dataset. Linear Regression is used as the baseline model, with Ridge and Lasso Regression included for comparison.

## Dataset
- Dataset: Ames Housing Dataset
- File: dataset/train.csv
- Total Records: 1,460
- Total Columns: 81
- Target Variable: SalePrice

## Technologies Used
- Python
- Pandas
- NumPy
- Matplotlib
- Seaborn
- Scikit-learn
- Jupyter Notebook

## Project Workflow
1. Data loading and exploration
2. Exploratory Data Analysis
3. Missing value analysis and handling
4. Correlation analysis
5. Feature selection
6. Categorical encoding and numerical imputation
7. 80/20 train-test split
8. Linear Regression model training
9. Model evaluation
10. Ridge and Lasso model comparison

## Model Performance

| Model | RMSE | R2 Score |
|---|---:|---:|
| Linear Regression | 33,578.11 | 0.8530 |
| Ridge Regression | 34,096.77 | 0.8484 |
| Lasso Regression | 33,701.33 | 0.8519 |

Linear Regression achieved the best R2 score of approximately 85.30% among the three comparison models on the selected test split.

## Project Structure
- dataset/ - Dataset
- notebooks/ - Jupyter Notebook
- outputs/figures/ - Generated visualizations
- reports/ - Analysis reports and predictions
- models/ - Saved trained models

## How to Run
1. Install Python.
2. Install dependencies using:
   pip install -r requirements.txt
3. Open the Jupyter Notebook:
   notebooks/House_Price_Prediction.ipynb
4. Run all cells.

## Conclusion
The project demonstrates house price prediction using Linear Regression and compares its performance with Ridge and Lasso Regression. Data preprocessing, visualization, model evaluation, and result reporting are included.
