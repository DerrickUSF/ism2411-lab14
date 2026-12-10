# 1. Filling missing quantities is the most ambiguous choice because the
#    mean can be distorted by unusually large orders. I would want to see
#    the original invoices and know why quantities were missing.
# 2. My comments explain why I drop missing order identifiers, fill numeric
#    values, and keep negative revenue. I would also document the effect of
#    unusual quantities on the mean so another analyst can review the choice.
# 3. I did not expect the maximum quantity to be 9999 or negative revenue
#    to appear. These show why checking business context matters before
#    treating every unusual value as an error.

from pathlib import Path
import pandas as pd

folder = Path(__file__).resolve().parent / 'data'

# Exercise 1 - Inspect
print('\nExercise 1')
df = pd.read_csv(folder / 'messy_sales.csv')
df.info()
print(df.isnull().sum())
# Quantity Sold has 94 missing values; Order ID has 31 and Order Date 25.
# Unit Price is text because prices contain currency formatting.
# Region and Customer ID also have 111 and 362 missing values respectively.

# Exercise 2 - Standardize column names
print('\nExercise 2')
df.columns = df.columns.str.lower().str.replace(' ', '_')
print(df.columns.tolist())

# Exercise 3 - Handle missing values
print('\nExercise 3')
print('Before:', df.shape)
# Use the column mean as instructed to keep rows with missing quantities.
# This mean is affected by the 9999 placeholders; in production I would
# validate those values before imputing quantities.
df['quantity_sold'] = df['quantity_sold'].fillna(df['quantity_sold'].mean())
# Orders without an ID or date cannot be reliably identified or dated.
df = df.dropna(subset=['order_id', 'order_date']).copy()
# Leave optional customer and region fields missing rather than invent data.
print('After:', df.shape)
print(df.isnull().sum())

# Exercise 4 - Fix types
print('\nExercise 4')
# Use the lab's requested conversion; mixed date formats and junk can become NaT.
df['order_date'] = pd.to_datetime(df['order_date'], errors='coerce')
print('Dates converted to NaT:', df['order_date'].isna().sum())
df['unit_price'] = df['unit_price'].str.replace('$', '', regex=False).str.replace(',', '', regex=False).astype(float)
# Integer conversion truncates fractional imputed quantities as instructed.
df['quantity_sold'] = df['quantity_sold'].astype(int)
df['revenue'] = (df['unit_price'] * df['quantity_sold']).round(2)
print(df.dtypes)

# Exercise 5 - Check duplicates
print('\nExercise 5')
print('Duplicates:', df.duplicated().sum())
df = df.drop_duplicates().copy()
print('After duplicates:', df.shape)

# Exercise 6 - Describe
print('\nExercise 6')
print(df.describe())
# A quantity of 9999 is an implausible placeholder rather than a real order.
# Negative revenue can represent returns, so keep it to reflect money refunded.
# The unusually high maximum and mean compared with the median suggest skew.
print('Placeholder rows:', (df['quantity_sold'] == 9999).sum())
df = df[df['quantity_sold'] != 9999].copy()
print('After removing placeholders:', df.shape)

# Exercise 7 - Save and reload
print('\nExercise 7')
output = folder / 'clean_sales.csv'
df.to_csv(output, index=False)
reloaded = pd.read_csv(output)
reloaded.info()
# CSV does not store date types; parse dates explicitly when loading again.
reloaded = pd.read_csv(output, parse_dates=['order_date'])
reloaded.info()
print('Saved:', output)
print('Final shape:', reloaded.shape)
