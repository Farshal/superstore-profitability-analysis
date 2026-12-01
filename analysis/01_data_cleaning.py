"""
Data Cleaning: Sample Superstore Dataset
=========================================
Purpose: validate the raw export, document every decision, and derive the
columns the analysis needs. The reasoning matters more than the output - a
reviewer wants to know why a change was made, not just that it was.

Run from this directory:
    python 01_data_cleaning.py
"""

import pandas as pd

RAW = "../data/superstore.csv"
CLEAN = "../data/superstore_clean.csv"

# 1. Load raw data
# The export is cp1252, not UTF-8: customer and product names contain accented
# characters (e.g. "Fritz" with a diaeresis) that break a UTF-8 read.
df = pd.read_csv(RAW, encoding="cp1252")
print(f"Raw data: {df.shape[0]} rows, {df.shape[1]} columns")

# 2. Completeness check
# Count before deciding anything. If a column were systematically empty the
# analysis built on it would be invalid, so this is checked explicitly rather
# than assumed.
nulls = df.isna().sum()
nulls = nulls[nulls > 0]
print(f"\nColumns with missing values: {len(nulls)}")
if len(nulls):
    print(nulls.to_string())
else:
    print("None - every column is fully populated.")

# 3. Duplicate check
# A full duplicate across all 21 columns is an export artefact rather than two
# separate valid transactions, so it would need dropping.
dupes = df.duplicated().sum()
print(f"Fully duplicated rows: {dupes}")
df_clean = df.drop_duplicates().copy()

# 4. Standardise data types
# Dates arrive as MM/DD/YYYY strings. Parsing is required before any monthly or
# yearly aggregation, and the explicit format avoids day/month ambiguity.
df_clean["Order Date"] = pd.to_datetime(df_clean["Order Date"], format="%m/%d/%Y")
df_clean["Ship Date"] = pd.to_datetime(df_clean["Ship Date"], format="%m/%d/%Y")

# 5. Text hygiene
# 16 product names carry leading or trailing whitespace, which would split the
# same product into two groups during aggregation.
text_cols = df_clean.select_dtypes(include="str").columns
before = df_clean[text_cols].astype(str).apply(lambda s: s != s.str.strip()).sum().sum()
for col in text_cols:
    df_clean[col] = df_clean[col].str.strip()
print(f"\nWhitespace fixed in {before} cells.")

# 6. Validate numeric ranges
# These would each indicate a corrupted export rather than a genuine outlier.
print("\nRange validation:")
print(f"  Sales <= 0:            {(df_clean['Sales'] <= 0).sum()}")
print(f"  Quantity <= 0:         {(df_clean['Quantity'] <= 0).sum()}")
print(f"  Discount outside 0-1:  {((df_clean['Discount'] < 0) | (df_clean['Discount'] > 1)).sum()}")
print(f"  Shipped before ordered: {(df_clean['Ship Date'] < df_clean['Order Date']).sum()}")

# 7. Derive analysis columns
df_clean["Order Year"] = df_clean["Order Date"].dt.year
df_clean["Order Month"] = df_clean["Order Date"].dt.to_period("M").astype(str)
df_clean["Shipping Days"] = (df_clean["Ship Date"] - df_clean["Order Date"]).dt.days
df_clean["Profit Margin"] = (df_clean["Profit"] / df_clean["Sales"]).round(4)

# 8. Save
df_clean.to_csv(CLEAN, index=False)
print(f"\nSaved: {CLEAN}")
print(f"Final shape: {df_clean.shape[0]} rows, {df_clean.shape[1]} columns")
print(f"Date range: {df_clean['Order Date'].min():%Y-%m-%d} to {df_clean['Order Date'].max():%Y-%m-%d}")