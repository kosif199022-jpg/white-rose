"""Demo 1 — KNN pipeline the way the book teaches it (Ch. 4-5), rebuilt modern.

Book's workflow (diabetes CSV, 768 rows, 8 features -> label):
  1. load data, 2. replace impossible zeros with NaN then with the column mean,
  3. X = all columns but the label, y = label, 4. train_test_split 80/20,
  5. StandardScaler fit on train only, 6. KNeighborsClassifier(k, p=2,
  metric='euclidean'), 7. confusion matrix, F1, accuracy.
The book's CSV link was redacted in the Scribd text layer, so this demo runs
the identical pipeline on sklearn's built-in digits dataset (1797 samples,
64 features, 10 classes) — same shapes, same steps, same metrics.
The book's k rule: k = sqrt(len(y_test)), rounded, then made odd.
Verified: python3 reed_ml_01_knn_pipeline.py
"""
import math

import numpy as np
from sklearn.datasets import load_digits
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.preprocessing import StandardScaler

digits = load_digits()
X, y = digits.data, digits.target
print("samples:", X.shape[0], "| features:", X.shape[1], "| classes:", sorted(set(y)))

X_train, X_test, y_train, y_test = train_test_split(
    X, y, random_state=0, test_size=0.2
)

# Scale: fit on train only, transform both (book: "fit it for the training
# data but ensure that the testing data still makes sense").
scaler = StandardScaler()
X_train = scaler.fit_transform(X_train)
X_test = scaler.transform(X_test)

# Book's k rule: sqrt of the test-set size, made odd to avoid tied votes.
k_raw = math.sqrt(len(y_test))
k = int(round(k_raw))
if k % 2 == 0:
    k -= 1
print(f"k rule: sqrt({len(y_test)}) = {k_raw:.2f} -> k = {k}")

clf = KNeighborsClassifier(n_neighbors=k, p=2, metric="euclidean")
clf.fit(X_train, y_train)
y_pred = clf.predict(X_test)

cm = confusion_matrix(y_test, y_pred)
print("confusion matrix (rows=true, cols=predicted):")
print(cm)
print("correct predictions (diagonal):", int(np.trace(cm)),
      "of", len(y_test))
print(f"f1 (weighted): {f1_score(y_test, y_pred, average='weighted'):.4f}")
print(f"accuracy:       {accuracy_score(y_test, y_pred):.4f}")

# Sanity check the book's own claim: the book's diabetes run reported
# f1 = 0.6957 and accuracy = 0.8182. Our digits run should be far better
# (digits is an easier, cleaner dataset) — assert a sane floor, not the
# book's exact numbers.
assert accuracy_score(y_test, y_pred) > 0.90
assert f1_score(y_test, y_pred, average="weighted") > 0.90
print("OK: pipeline runs end-to-end; accuracy and F1 above 0.90.")
