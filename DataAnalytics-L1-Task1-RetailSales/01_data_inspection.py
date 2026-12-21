
import pandas as pd
import numpy as np

# Load the retail sales dataset
df = pd.read_csv("dataset/retail_sales_dataset.csv")

# Display first 5 records
print("\nFIRST 5 ROWS:")
print(df.head())

# Display dataset information
print("\nDATASET INFORMATION:")
print(df.info())

# Display number of rows and columns
print("\nDATASET SHAPE:")
print(df.shape)

# Check missing values
print("\nMISSING VALUES:")
print(df.isnull().sum())

# Check column names
print("\nCOLUMN NAMES:")
print(df.columns.tolist())
