"""Demo 6 — The book's TensorFlow exercises, rebuilt the modern way (Ch. 6).

The book teaches TensorFlow 1: build a data-flow graph, create a session,
run it; variables/constants/placeholders, `tf.Session`, `feed_dict`.
That API is retired. In TensorFlow 2 the execution is eager — no sessions,
no placeholders — and the idiomatic way to build a network is Keras.
This demo shows the modern equivalent of the book's two exercises:
  1. constants/variables/arithmetic -> eager tensors and tf.Variable;
  2. a small feedforward network (input -> hidden -> output) trained on
     the digits dataset, the book's own "handwritten digit classification"
     use case for TensorFlow.
Run with the venv python that has TensorFlow installed:
    ~/tmp_venv_tf/bin/python reed_ml_06_tf2_mlp.py
Verified: python3 reed_ml_06_tf2_mlp.py  (TF 2.22.0)
"""
import numpy as np
import tensorflow as tf
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split

print("tensorflow", tf.__version__, "| eager execution:", tf.executing_eagerly())

# --- 1. The book's first exercise, modern: variables, constants, update ----
# Book (TF1): first = tf.Variable(0); second = tf.constant(1);
# new_value = tf.add(first, second); update = tf.assign(first, new_value);
# then a session loop printing 1..5.
first = tf.Variable(0, dtype=tf.int32)   # trainable parameter, like a weight
second = tf.constant(1, dtype=tf.int32)  # never changes
for _ in range(5):
    first.assign_add(second)             # update: first = first + 1
print("counter after 5 updates:", int(first.numpy()), "(book's session loop printed 1..5)")

# Book's placeholder exercise (TF1): a = tf.placeholder(tf.float32); b = a*2;
# sess.run(b, feed_dict={a: 3}) -> 6.0. Modern: just call a function.
double = tf.function(lambda a: a * 2)
print("placeholder exercise, modern: double(3.0) =",
      float(double(tf.constant(3.0))), "| double([3,5,7]) =",
      double(tf.constant([3.0, 5.0, 7.0])).numpy())

# --- 2. Feedforward network on handwritten digits (the book's TF use case) --
digits = load_digits()
X = digits.data.astype("float32") / 16.0   # scale 0..16 -> 0..1
y = digits.target
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=0)

model = tf.keras.Sequential([
    tf.keras.layers.Input(shape=(64,)),          # input layer: 8x8 pixels
    tf.keras.layers.Dense(64, activation="relu"),  # hidden layer
    tf.keras.layers.Dense(32, activation="relu"),  # hidden layer
    tf.keras.layers.Dense(10, activation="softmax"),  # output layer: 10 digits
])
model.compile(optimizer="adam",
              loss="sparse_categorical_crossentropy",
              metrics=["accuracy"])
history = model.fit(X_train, y_train, epochs=15, batch_size=32,
                    verbose=0)
loss, acc = model.evaluate(X_test, y_test, verbose=0)
print(f"digits MLP: test loss {loss:.4f} | test accuracy {acc:.4f}")
print("final training accuracy:",
      f"{history.history['accuracy'][-1]:.4f}")

assert acc > 0.95
print("OK: eager TF2, no sessions/placeholders; Keras MLP > 0.95 on digits.")
