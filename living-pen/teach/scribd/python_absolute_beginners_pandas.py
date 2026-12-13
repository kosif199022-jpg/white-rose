"""Pandas taste from 'Python for Absolute Beginners' (Theobald, 2021), ch. 15.

The book converts a dict to a DataFrame, imports a CSV (the classic 'tips'
dataset: total_bill, tip, sex, day, time, size), then uses head(), column
selection, slicing, shape, describe(), corr(), max/min, len() and unique().

Here we rebuild the same moves on a small built-in table (no network, no
external CSV), so the script runs anywhere pandas is installed.

Run: python3 python_absolute_beginners_pandas.py
"""

import pandas as pd

# --- 15.2: dict -> DataFrame (the book's first dataframe) --------------------
people = {"name": ["Mike", "Sara", "Tom"], "age": [50, 60, 31]}
df_people = pd.DataFrame(people)
assert list(df_people.columns) == ["name", "age"]
assert df_people.shape == (3, 2)            # 3 rows, 2 columns
assert df_people["age"].max() == 60

# --- 15.3: a CSV-like table, built in-memory (book used the 'tips' CSV) -----
tips = pd.DataFrame(
    {
        "total_bill": [16.99, 10.34, 21.01, 23.68, 24.59, 50.81, 3.07],
        "tip": [1.01, 1.66, 3.50, 3.31, 3.61, 10.00, 1.00],
        "sex": ["Female", "Male", "Male", "Male", "Female", "Male", "Female"],
        "day": ["Sun", "Sun", "Sun", "Sun", "Sun", "Sat", "Sat"],
        "size": [2, 3, 3, 2, 4, 3, 1],
    }
)

# --- head(): preview the first 5 rows ----------------------------------------
assert tips.head().shape == (5, 5)
assert tips.head(2)["total_bill"].tolist() == [16.99, 10.34]

# --- 15.4: column selection + slicing -----------------------------------------
assert tips["tip"].tolist()[:3] == [1.01, 1.66, 3.50]
assert tips[2:4]["total_bill"].tolist() == [21.01, 23.68]

# --- shape: rows x columns -----------------------------------------------------
assert tips.shape == (7, 5)

# --- describe(): mean / std / min / max of the numeric columns ----------------
summary = tips.describe()
assert abs(summary.loc["mean", "total_bill"] - 21.498571) < 1e-5
assert summary.loc["max", "tip"] == 10.00

# --- corr(): correlation between numeric columns -------------------------------
corr = tips["total_bill"].corr(tips["tip"])
assert 0.5 < corr <= 1.0                    # bigger bills tend to mean bigger tips

# --- 15.5: plain Python functions applied to a column --------------------------
assert tips["tip"].max() == 10.00           # highest tip: $10
assert tips["tip"].min() == 1.00            # lowest tip: $1
assert len(tips["sex"]) == 7
assert len(tips["sex"].unique()) == 2       # Female and Male only
assert tips["total_bill"].max() == 50.81    # book's challenge answer
assert tips["total_bill"].min() == 3.07
assert len(tips["size"]) == 7
assert len(tips["day"].unique()) == 2       # Sun and Sat in this sample

print("PANDAS TASTE: all assertions passed")
print(tips.head())
print(tips.describe())
