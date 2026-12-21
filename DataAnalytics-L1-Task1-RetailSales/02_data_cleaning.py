
import pandas as pd

# Load the original dataset
df = pd.read_csv("dataset/retail_sales_dataset.csv")

print("BEFORE CLEANING")
print("Dataset shape:", df.shape)

# Remove extra spaces from text columns
for col in df.select_dtypes(include="object").columns:
    df[col] = df[col].str.strip()

# Convert Date column into datetime format
df["Date"] = pd.to_datetime(df["Date"], errors="coerce")

# Check invalid dates
print("\nInvalid dates:", df["Date"].isna().sum())

# Check duplicate rows
print("Duplicate rows:", df.duplicated().sum())

# Remove duplicate rows
df = df.drop_duplicates()

# Save cleaned dataset
df.to_csv("output/retail_sales_cleaned.csv", index=False)

print("\nAFTER CLEANING")
print("Dataset shape:", df.shape)
print("Missing values:")
print(df.isnull().sum())

print("\nCleaned dataset saved successfully!")
