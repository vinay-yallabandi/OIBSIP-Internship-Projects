
# Retail Sales Data Analysis

## 1. Project Overview

This project focuses on Exploratory Data Analysis (EDA) of a Retail Sales Dataset as part of the OIBSIP Data Analytics Internship â€“ Level 1, Task 1.

The objective is to analyze retail transactions, identify customer purchasing patterns, understand sales trends, and generate useful business recommendations.

## 2. Project Objectives

- Inspect and understand the retail sales dataset.
- Clean and prepare the data for analysis.
- Calculate descriptive statistics.
- Analyze monthly and quarterly sales trends.
- Study customer demographics based on gender and age.
- Analyze product category revenue and quantity.
- Identify correlations between numerical variables.
- Generate business insights and recommendations.

## 3. Dataset Information

- Dataset: Retail Sales Dataset
- Total Records: 1,000
- Total Columns: 9
- Date Range: January 1, 2023 to January 1, 2024
- Missing Values: 0
- Duplicate Records: 0

### Dataset Columns

1. Transaction ID
2. Date
3. Customer ID
4. Gender
5. Age
6. Product Category
7. Quantity
8. Price per Unit
9. Total Amount

## 4. Technologies Used

- Python
- Pandas
- NumPy
- Matplotlib
- Seaborn
- Jupyter Notebook
- Visual Studio Code

## 5. Analysis Performed

### Data Inspection
Checked dataset dimensions, column names, data types, and missing values.

### Data Cleaning
Converted dates into datetime format and checked duplicates and missing values.

### Descriptive Statistics
Calculated mean, median, mode, and standard deviation.

### Sales Analysis
Analyzed monthly and quarterly sales trends.

### Customer Analysis
Analyzed gender distribution and customer age groups.

### Product Category Analysis
Compared revenue and quantity across product categories.

### Correlation Analysis
Created a correlation matrix and heatmap.

### Business Insights
Generated business insights and actionable recommendations.

## 6. Key Findings

- Total Transactions: 1,000
- Total Revenue: 456,000 (dataset amount units)
- Average Transaction Amount: 456
- Highest Revenue Category: Electronics
- Electronics Revenue: 156,905
- Lowest Revenue Category: Beauty
- Beauty Revenue: 143,515
- Highest Sales Month: May 2023
- Highest Monthly Sales: 53,150
- Lowest Complete Sales Month: September 2023
- Lowest Complete Monthly Sales: 23,620
- Female Transactions: 510 (51%)
- Male Transactions: 490 (49%)
- Most Common Age Group: 46-55

Note: January 2024 contains only two transactions from January 1. It is excluded from full-month sales comparisons.

## 7. Business Recommendations

1. Maintain sufficient inventory for the Electronics category.
2. Review product demand, pricing, and promotions in the Beauty category.
3. Study the sales pattern in May 2023 to plan future marketing campaigns.
4. Investigate lower sales during September 2023.
5. Study customer purchasing patterns across gender and age groups to improve marketing strategies.

## 8. Project Output

The output folder contains:

- Cleaned dataset
- Descriptive statistics
- Monthly sales analysis
- Quarterly sales analysis
- Gender analysis
- Age group analysis
- Product category analysis
- Correlation matrix
- Sales charts
- Business insights report
- Business recommendations

## 9. How to Run the Project

Run the following commands from the project folder:

```powershell
python .\01_data_inspection.py
python .\02_data_cleaning.py
python .\03_descriptive_statistics.py
python .\04_sales_analysis.py
python .\05_customer_analysis.py
python .\06_product_analysis.py
python .\07_correlation_heatmap.py
python .\08_business_insights.py
```

## 10. Project Limitation

The supplied dataset contains Product Category information but does not include individual product names or product IDs. Therefore, individual Top 10 Products cannot be identified using this dataset.

## 11. Conclusion

This project demonstrates how Python-based data analysis can help understand retail sales performance, customer demographics, and product category trends.

The findings provide useful insights for improving inventory planning, marketing strategies, and business decisions.

---

**Project:** Retail Sales Data Analysis  
**Internship:** OIBSIP - Data Analytics
**Task:** Level 1 - Task 1

