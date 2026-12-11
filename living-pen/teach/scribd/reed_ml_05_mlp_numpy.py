"""Demo 5 — A neural network from scratch in pure NumPy (Ch. 6-7).

The book teaches TensorFlow 1 style: build a data-flow graph, create a
session, run it; variables/constants/placeholders, `tf.Session`,
`feed_dict`. That API is retired (TF 2 is eager; sessions and placeholders
are gone), so this demo teaches the same ideas the book is *about* —
input layer, hidden layer, weights and biases updated by backpropagation —
with the smallest possible honest implementation: a 2-layer network
(2 -> 4 -> 1, sigmoid) that learns XOR, the classic non-linear problem a
single perceptron cannot solve. No framework needed; every step is visible.
If TensorFlow is installed, reed_ml_06_tf2_mlp.py shows the modern
equivalent (Keras, eager, no sessions).
Verified: python3 reed_ml_05_mlp_numpy.py
"""
import numpy as np

rng = np.random.default_rng(0)


def sigmoid(z):
    return 1 / (1 + np.exp(-z))


def sigmoid_deriv(a):
    return a * (1 - a)


# XOR: the textbook case where a hidden layer is REQUIRED.
X = np.array([[0, 0], [0, 1], [1, 0], [1, 1]], dtype=float)
y = np.array([[0], [1], [1], [0]], dtype=float)

# Weights/biases: input(2) -> hidden(4) -> output(1). Small random start.
W1 = rng.normal(0, 1, (2, 4))
b1 = np.zeros((1, 4))
W2 = rng.normal(0, 1, (4, 1))
b2 = np.zeros((1, 1))
lr = 0.5

for epoch in range(10_001):
    # Forward pass: input -> hidden -> output.
    h = sigmoid(X @ W1 + b1)          # hidden layer activations
    out = sigmoid(h @ W2 + b2)        # output layer prediction
    # Backpropagation: error at the output flows back to correct the
    # weights, exactly as the book describes for multi-layer perceptrons.
    err_out = out - y
    d_out = err_out * sigmoid_deriv(out)
    err_h = d_out @ W2.T
    d_h = err_h * sigmoid_deriv(h)
    # Gradient descent updates.
    W2 -= lr * h.T @ d_out
    b2 -= lr * d_out.sum(axis=0, keepdims=True)
    W1 -= lr * X.T @ d_h
    b1 -= lr * d_h.sum(axis=0, keepdims=True)
    if epoch % 2000 == 0:
        loss = float(np.mean(err_out ** 2))
        print(f"epoch {epoch:6d}  mean squared error {loss:.4f}")

h = sigmoid(X @ W1 + b1)
out = sigmoid(h @ W2 + b2)
print("predictions:", np.round(out.ravel(), 3), " targets:", y.ravel())
pred = (out > 0.5).astype(int)
print("XOR learned:", bool(np.array_equal(pred, y)))
assert np.array_equal(pred, y)
print("OK: 2-layer network with backpropagation solves XOR — a single")
print("    perceptron (one layer, no hidden layer) provably cannot.")
