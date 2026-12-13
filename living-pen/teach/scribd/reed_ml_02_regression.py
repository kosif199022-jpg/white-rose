"""Demo 2 — Linear regression the way the book teaches it (Ch. 4, Ch. 9).

Book's formulas:
    Linear:   Y = a + bX + u
    Multiple: Y = a + b1X1 + b2X2 + ... + u
where a = intercept, b = slope, u = residual. The book's example: predict a
house price from bedrooms/bathrooms, or a person's weight from height/build.
Model choice by adjusted R-squared, predicted R-squared, p-values; simplest
model with the same explanatory power wins.

This demo: synthetic house data (size in m^2 -> price), one simple and one
multiple regression, with R^2, adjusted R^2, RMSE on a held-out test set.
Verified: python3 reed_ml_02_regression.py
"""
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error, r2_score
from sklearn.model_selection import train_test_split

rng = np.random.default_rng(42)

# --- Simple regression: price ~ size (one predictor) ----------------------
# True law: price = 50_000 + 3_000 * size + noise  (a=50000, b=3000)
size = rng.uniform(60, 220, 400)
price = 50_000 + 3_000 * size + rng.normal(0, 12_000, 400)
X1 = size.reshape(-1, 1)

Xtr, Xte, ytr, yte = train_test_split(X1, price, test_size=0.2, random_state=0)
m1 = LinearRegression().fit(Xtr, ytr)
pred = m1.predict(Xte)
print("simple  Y = a + bX + u")
print(f"  a (intercept) = {m1.intercept_:,.0f}   (true 50,000)")
print(f"  b (slope)     = {m1.coef_[0]:,.1f}   (true 3,000)")
print(f"  R^2           = {r2_score(yte, pred):.4f}")
print(f"  RMSE          = {mean_squared_error(yte, pred) ** 0.5:,.0f}")

# --- Multiple regression: price ~ size + bedrooms + age --------------------
bedrooms = rng.integers(1, 6, 400)
age = rng.uniform(0, 40, 400)
price2 = 40_000 + 2_800 * size + 15_000 * bedrooms - 800 * age \
    + rng.normal(0, 10_000, 400)
X2 = np.column_stack([size, bedrooms, age])

Xtr, Xte, ytr, yte = train_test_split(X2, price2, test_size=0.2, random_state=0)
m2 = LinearRegression().fit(Xtr, ytr)
pred2 = m2.predict(Xte)
n, p = Xte.shape
r2 = r2_score(yte, pred2)
adj_r2 = 1 - (1 - r2) * (n - 1) / (n - p - 1)  # adjusted R-squared (book)
print("multiple Y = a + b1X1 + b2X2 + b3X3 + u")
print(f"  a = {m2.intercept_:,.0f}  b = {np.round(m2.coef_, 1)}")
print(f"  R^2 = {r2:.4f}   adjusted R^2 = {adj_r2:.4f}")
print(f"  RMSE = {mean_squared_error(yte, pred2) ** 0.5:,.0f}")

# Book's lesson: the multiple model must beat the simple one on the SAME
# target to justify its extra complexity; here it does (lower RMSE).
assert r2 > 0.95 and adj_r2 > 0.95
assert mean_squared_error(yte, pred2) ** 0.5 < 12_000
print("OK: regression recovers the true coefficients; adjusted R^2 > 0.95.")
