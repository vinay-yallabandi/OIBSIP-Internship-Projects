# Titanic Data Cleaning and Preprocessing

## Project Overview
This project focuses on cleaning, preprocessing and analyzing the Titanic passenger dataset using Python.

## Project Objectives
- Explore the original dataset.
- Identify missing values and duplicate records.
- Handle missing data.
- Standardize categorical columns.
- Detect numerical outliers using the IQR method.
- Compare original and cleaned datasets.
- Generate visualizations and reports.

## Dataset Details
- Dataset: Titanic Passenger Dataset
- Source: https://github.com/datasciencedojo/datasets
- Original Records: 891
- Total Columns: 12

## Technologies Used
- Python
- Pandas
- NumPy
- Matplotlib
- Jupyter Notebook
- IPython Kernel

## Data Cleaning Process

### Age
Missing Age values were replaced using median values grouped by Passenger Class and Sex. Remaining missing values were filled using the overall median.

### Cabin
Missing Cabin values were replaced with Unknown.

### Embarked
Missing Embarked values were replaced with the most frequent category.

### Text Standardization
- Sex values converted to lowercase.
- Embarked values converted to uppercase.

## Outlier Detection
The Interquartile Range (IQR) method was applied to:
- Age: 33 outliers
- Fare: 116 outliers
- SibSp: 46 outliers
- Parch: 213 outliers

Detected outliers were retained because they may represent valid passenger information.

## Final Results
- Original Records: 891
- Cleaned Records: 891
- Original Missing Values: 866
- Remaining Missing Values: 0
- Duplicate Rows: 0
- Visualization Charts: 5
- Executed Notebook Code Cells: 13

## Project Structure

- dataset/ - Original Titanic dataset
- notebooks/ - Jupyter Notebook analysis
- outputs/ - Cleaned dataset
- outputs/figures/ - Visualization charts
- reports/ - Data quality and outlier reports

## How to Run

Activate the Python environment:

```powershell
& "D:\OIBSIP\.venv\Scripts\Activate.ps1"
```

Set the Jupyter data location:

```powershell
$env:JUPYTER_DATA_DIR = "D:\OIBSIP\jupyter_data"
```

Execute the Notebook:

```powershell
python -m jupyter nbconvert --to notebook --execute ".\notebooks\Titanic_Data_Cleaning.ipynb" --inplace --ExecutePreprocessor.kernel_name=oibsip-venv-d --ExecutePreprocessor.timeout=600
```

## Conclusion

The Titanic dataset was successfully cleaned and preprocessed. All missing values were handled, five visualization charts were generated, and an outlier analysis report was created. The cleaned dataset is ready for further analysis.
