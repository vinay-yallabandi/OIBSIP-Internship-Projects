# Customer Segmentation Analysis

## Project Overview
This project analyzes customer purchasing behavior using RFM Analysis and K-Means Clustering.

## Dataset
Source: UCI Online Retail Dataset
https://archive.ics.uci.edu/dataset/352/online+retail

- Original transactions: 541,909
- Cleaned transactions: 392,692
- Unique customers: 4,338
- Unique invoices: 18,532

## Technologies
- Python
- Pandas
- NumPy
- Scikit-learn
- Matplotlib
- Seaborn
- Openpyxl

## Data Cleaning
- Removed duplicate records.
- Removed records with missing Customer IDs.
- Excluded cancelled invoices.
- Removed invalid dates and numeric values.
- Kept positive quantities and unit prices.
- Created TotalPrice for revenue analysis.

## RFM Analysis
- Recency: Days since the last purchase.
- Frequency: Number of unique invoices.
- Monetary: Total purchase value.

## K-Means Clustering
- Log transformation and standardization applied.
- Tested cluster counts from 2 to 6.
- Selected clusters: 2
- Best tested Silhouette Score: 0.4278

## Customer Segments

### Cluster 0 - Low-Engagement Customers
- Customers: 2,671
- Customer share: 61.57%
- Average Recency: 134.12 days
- Average Frequency: 1.67
- Average Monetary: 495.43
- Recommendation: Re-engagement campaigns and targeted offers.

### Cluster 1 - High-Value Active Customers
- Customers: 1,667
- Customer share: 38.43%
- Average Recency: 25.91 days
- Average Frequency: 8.44
- Average Monetary: 4,537.44
- Recommendation: Loyalty rewards and personalized offers.

## Project Structure
- dataset/ - Original and cleaned datasets
- notebooks/ - Analysis notebooks
- src/ - Python source files
- outputs/ - Analysis results
- outputs/figures/ - Visualization charts
- reports/ - Business insights report

## How to Run
Open PowerShell in the project folder:
cd D:\OIBSIP\Customer-Segmentation-Analysis
Use the Python environment at D:\OIBSIP\.venv\Scripts\python.exe
Run the Python scripts in this order:
1. python src/data_cleaning.py
2. python src/rfm_analysis.py
3. python src/segment_customers.py
4. python src/visualize_segments.py
5. python src/business_insights.py

## Conclusion
This project identifies two customer groups using purchasing behavior. The insights help businesses understand customer engagement and plan targeted marketing strategies.

## Dataset Attribution and License

Chen, D. (2015). Online Retail [Dataset].
UCI Machine Learning Repository.
https://doi.org/10.24432/C5BW33

License: Creative Commons Attribution 4.0 International (CC BY 4.0).
