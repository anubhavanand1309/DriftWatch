"""Split one CSV into an "old" and a "new" part, to try DriftWatch on real data.

Usage:
    python split_dataset.py your_file.csv column_name

Rows are sorted by column_name. The lower half becomes the old data and the
upper half becomes the new data, so that column (and anything related to it)
will show drift. Good choices are a date, year or age column.
"""

import os
import sys

import pandas as pd

if len(sys.argv) != 3:
    print("Usage: python split_dataset.py your_file.csv column_name")
    sys.exit(1)

path, column = sys.argv[1], sys.argv[2]
df = pd.read_csv(path)

if column not in df.columns:
    print("Column not found. Available columns:", ", ".join(map(str, df.columns)))
    sys.exit(1)

df = df.sort_values(column).reset_index(drop=True)
half = len(df) // 2

os.makedirs("sample_data", exist_ok=True)
name = os.path.splitext(os.path.basename(path))[0]
old_path = f"sample_data/{name}_old.csv"
new_path = f"sample_data/{name}_new.csv"
df.iloc[:half].to_csv(old_path, index=False)
df.iloc[half:].to_csv(new_path, index=False)

print(f"Created {old_path} ({half} rows) and {new_path} ({len(df) - half} rows)")
