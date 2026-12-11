"""Demo 3 — The book's model zoo (Ch. 13) compared on one dataset.

Models the book surveys: decision tree, ensemble (bagging/boosting — here
RandomForest), linear regression (demo 2), K-means clustering (unsupervised),
neural network (MLPClassifier — sklearn's feedforward net with
backpropagation), support vector machine (hyperplane separator), plus KNN
(demo 1). Same train/test split for all, so the accuracies are comparable.
K-means is unsupervised: it gets no labels, so we score it by how purely
each cluster maps to one true class (cluster purity).
Verified: python3 reed_ml_03_models.py
"""
import numpy as np
from sklearn.cluster import KMeans
from sklearn.datasets import load_digits
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split
from sklearn.neural_network import MLPClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier

X, y = load_digits(return_X_y=True)
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=0
)
scaler = StandardScaler()
X_train = scaler.fit_transform(X_train)
X_test = scaler.transform(X_test)

models = {
    "decision tree": DecisionTreeClassifier(random_state=0),
    "random forest (bagging ensemble)": RandomForestClassifier(
        n_estimators=100, random_state=0),
    "support vector machine": SVC(),
    "neural net (MLP, 1 hidden layer of 100)": MLPClassifier(
        hidden_layer_sizes=(100,), max_iter=500, random_state=0),
}
print(f"{'model':42s} {'accuracy':>8s}")
results = {}
for name, model in models.items():
    model.fit(X_train, y_train)
    acc = accuracy_score(y_test, model.predict(X_test))
    results[name] = acc
    print(f"{name:42s} {acc:8.4f}")

# K-means: unsupervised — no labels at fit time. Purity = fraction of points
# in clusters whose majority true label matches the point's label.
km = KMeans(n_clusters=10, n_init=10, random_state=0).fit(X_train)
clusters = km.labels_
purity = 0
for c in range(10):
    members = y_train[clusters == c]
    if len(members):
        purity += max(np.bincount(members, minlength=10))
purity /= len(y_train)
print(f"{'k-means (unsupervised, purity)':42s} {purity:8.4f}")
results["k-means purity"] = purity

# Book's claims to check: ensembles beat single trees; SVM and neural nets
# are strong on this kind of data; unsupervised purity trails supervised
# accuracy because the algorithm never saw the labels.
assert results["random forest (bagging ensemble)"] > \
    results["decision tree"]
assert results["support vector machine"] > 0.95
assert results["neural net (MLP, 1 hidden layer of 100)"] > 0.95
assert purity < results["decision tree"]
print("OK: ensemble > single tree; SVM and MLP > 0.95; k-means trails, "
      "as expected without labels.")
