"""Demo 4 — KNN from scratch in pure NumPy (Ch. 5), no sklearn.

The book's core idea: "similar things are closer together". Distance is the
Euclidean distance — Pythagoras in n dimensions:
    d = sqrt((x1-y1)^2 + (x2-y2)^2 + ...)

The book's worked example: A = (2, 5), B = (1, 0)
    c = sqrt((2-1)^2 + (5-0)^2) = sqrt(1 + 25) = sqrt(26) = 5.099
We verify that number first, then build a tiny KNN (majority vote of the k
nearest neighbours; regression variant returns the mean) and test it on the
iris dataset loaded from sklearn's bundled copy (features only — the
classifier itself is ours). k follows the book's rule: sqrt(n), made odd.
Verified: python3 reed_ml_04_knn_from_scratch.py
"""
import math

import numpy as np
from sklearn.datasets import load_iris


def euclidean(a, b):
    """Pythagoras in n dimensions."""
    return math.sqrt(sum((float(x) - float(y)) ** 2 for x, y in zip(a, b)))


# --- Book's worked example, verified exactly -------------------------------
d = euclidean((2, 5), (1, 0))
print(f"book example: d((2,5),(1,0)) = {d:.3f}  (book says 5.099)")
assert abs(d - 5.099) < 0.001


def knn_predict(X_train, y_train, x_query, k):
    """Majority vote of the k nearest neighbours (classification)."""
    dists = [(euclidean(x_query, x), label)
             for x, label in zip(X_train, y_train)]
    dists.sort(key=lambda t: t[0])
    nearest = [label for _, label in dists[:k]]
    # mode of the k labels
    return max(set(nearest), key=nearest.count)


def knn_predict_regression(X_train, y_train, x_query, k):
    """Mean of the k nearest neighbours' values (regression variant)."""
    dists = sorted((euclidean(x_query, x), v)
                   for x, v in zip(X_train, y_train))
    return sum(v for _, v in dists[:k]) / k


# --- Test on iris: deterministic split, features standardised by hand ------
iris = load_iris()
X, y = iris.data, iris.target
rng = np.random.default_rng(0)
idx = rng.permutation(len(X))
train_idx, test_idx = idx[:120], idx[120:]
X_train, y_train = X[train_idx], y[train_idx]
X_test, y_test = X[test_idx], y[test_idx]
mu, sigma = X_train.mean(axis=0), X_train.std(axis=0)
X_train = (X_train - mu) / sigma
X_test = (X_test - mu) / sigma

k = int(round(math.sqrt(len(X_train))))
if k % 2 == 0:
    k -= 1
print(f"n_train = {len(X_train)}, k = sqrt({len(X_train)}) -> {k}")
preds = [knn_predict(X_train, y_train, x, k) for x in X_test]
acc = sum(int(p == t) for p, t in zip(preds, y_test)) / len(y_test)
print(f"from-scratch KNN accuracy on iris: {acc:.4f}")
assert acc > 0.90

# Regression variant sanity check: predict a value, not a label.
vals = np.array([1.0, 2.0, 3.0, 10.0])
pts = np.array([[0.0], [1.0], [2.0], [3.0]])
print("regression variant: neighbours of 1.4 with k=3 ->",
      f"{knn_predict_regression(pts, vals, [1.4], 3):.2f} (expect 2.00)")
assert abs(knn_predict_regression(pts, vals, [1.4], 3) - 2.0) < 1e-9
print("OK: book's 5.099 reproduced; from-scratch KNN > 0.90 on iris.")
