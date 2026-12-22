# Dataset

`retail_sales_dataset.csv` is the ORIGINAL dataset from the OIBSIP
"Retail Sales Data Analysis" task (also published on Kaggle as
"Retail Sales Dataset"). 1,000 rows, 9 columns, January 2023 - January 2024.

IMPORTANT: this file is the source of truth. Do not modify it.
The dashboard reads it only through the import command; all aggregates shown
in the dashboard are computed from the imported database copy.

## Data dictionary

| Column | Type | Description | Example |
|---|---|---|---|
| Transaction ID | int | Unique transaction identifier | 1 |
| Date | date | Date of the transaction (YYYY-MM-DD) | 2023-11-24 |
| Customer ID | str | Unique customer identifier | CUST001 |
| Gender | str | Customer gender (Male / Female) | Male |
| Age | int | Customer age in years | 34 |
| Product Category | str | Category: Beauty, Clothing, Electronics | Beauty |
| Quantity | int | Units purchased per transaction (1-4) | 3 |
| Price per Unit | int | Unit price (25-500) | 50 |
| Total Amount | int | Line total = Quantity x Price per Unit | 150 |

## Known data-quality notes (from the original analysis)

- No missing values, no duplicate transaction IDs, no invalid dates.
- Business rule `Total Amount = Quantity x Price per Unit` holds for all rows.
- January 2024 is PARTIAL: it only contains 2024-01-01 (2 rows, revenue 1,530).
  The original notebook excludes it from best/worst month comparisons, and the
  dashboard's insights engine does the same.

## Verify the dataset matches the notebook results

```
python manage.py verify_analysis
```

## Re-import / replace the data

```
python manage.py import_sales_data
python manage.py import_sales_data --csv path/to/other.csv
```
