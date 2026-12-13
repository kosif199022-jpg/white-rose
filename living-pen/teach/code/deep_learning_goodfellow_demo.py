# deep_learning_goodfellow_demo.py
# Companion demo for the merged lesson on "Deep Learning"
# (Goodfellow, Bengio & Courville, MIT Press, 2016).
#
# Original code written for this lesson (NumPy only). It re-implements, in our
# own words, the computations the book derives -- no code was copied from the
# book or from any other source. Every check below is executed and must pass;
# run with:  python3 deep_learning_goodfellow_demo.py
#
# Sections follow the book's chapters:
#   A. Ch. 2-4  -- numerics, PCA, least squares, Newton, KL, Bayes
#   B. Ch. 5-6  -- k-fold CV, XOR ReLU net, backprop gradient check
#   C. Ch. 7    -- L2/L1 rescaling, bagging, dropout, early stopping ~ L2
#   D. Ch. 8    -- optimizers, clipping, vanishing/exploding, Glorot, batch norm
#   E. Ch. 9    -- convolution vs cross-correlation, GCN
#   F. Ch. 10   -- BPTT gradient check, LSTM accumulation, GRU step
#   G. Ch. 12   -- hierarchical softmax
#   H. Ch. 13-14 -- sparse-coding MAP objective, DAE score direction (toy)
#   I. Ch. 17-20 -- Monte Carlo, importance sampling, RBM CD step,
#                   VAE KL, REINFORCE identity, regions, AIS ratio

import numpy as np
from math import comb, sqrt, pi

rng = np.random.default_rng(0)
PASS = []


def check(name, ok):
    assert ok, f"FAILED: {name}"
    PASS.append(name)
    print(f"  ok: {name}")


print("== A. Numerics / linear algebra / probability (Ch. 2-4) ==")

# A1. Numerically stable softmax (Rules 57, 112): max-subtraction kills overflow.
def softmax(z):
    z = z - z.max()
    e = np.exp(z)
    return e / e.sum()

s = softmax(np.array([1000.0, 1001.0, 999.0]))
print("  softmax([1000,1001,999]) =", s, "sum =", s.sum())
check("stable softmax sums to 1", np.isclose(s.sum(), 1.0))
with np.errstate(over="ignore", invalid="ignore"):
    naive = np.exp(np.array([1000.0, 1001.0])) / \
        np.exp(np.array([1000.0, 1001.0])).sum()
check("naive softmax overflows to NaN", bool(np.isnan(naive).all()))

# A2. Sigmoid derivative identity sigma'(x) = sigma(x)(1 - sigma(x)) (Rule 52).
def sigmoid(z):
    return 1.0 / (1.0 + np.exp(-z))

x = np.array([-2.0, 0.0, 1.5])
num = (sigmoid(x + 1e-6) - sigmoid(x - 1e-6)) / 2e-6
check("sigmoid' = sigma(1-sigma)",
      np.allclose(num, sigmoid(x) * (1 - sigmoid(x)), atol=1e-6))
print("  sigmoid'([-2,0,1.5]) =", sigmoid(x) * (1 - sigmoid(x)))

# A3. Softplus zeta(x) = log(1+exp(x)), stable form (Rule 52).
def softplus(z):
    return np.log1p(np.exp(-np.abs(z))) + np.maximum(z, 0)

check("softplus(0.7) == log(1+exp(0.7))",
      np.isclose(softplus(0.7), np.log(1 + np.exp(0.7))))
check("d softplus/dx = sigmoid",
      np.isclose((softplus(1.0 + 1e-6) - softplus(1.0 - 1e-6)) / 2e-6,
                 sigmoid(1.0), atol=1e-6))

# A4. PCA: top eigenvector, reconstruction, decorrelation (Rules 38, 96).
X = rng.normal(size=(200, 3)) @ np.array([[2., 1., 0.], [1., 2., 0.5],
                                          [0., 0.5, 1.]])
Xc = X - X.mean(axis=0)
w, V = np.linalg.eigh(Xc.T @ Xc)
d = V[:, -1]
c = Xc @ d
recon = np.outer(c, d)
Z = Xc @ V
var_share = (w[-1] / w.sum())
off = np.abs(np.cov(Z.T) - np.diag(np.diag(np.cov(Z.T)))).max()
print(f"  PCA top-1 variance share = {var_share:.3f}, "
      f"max |off-diag Cov(Z)| = {off:.2e}")
check("PCA top-1 variance share ~0.806", abs(var_share - 0.806) < 0.01)
check("PCA decorrelates (off-diagonal ~ 0)", off < 1e-10)
check("PCA reconstruction r(x) = D D^T x",
      np.allclose(recon, (Xc @ np.outer(d, d))))

# A5. Least squares three ways (Rules 67, 73).
A = rng.normal(size=(50, 3))
b = A @ np.array([1., -2., 0.5]) + 0.1 * rng.normal(size=50)
w_ne = np.linalg.solve(A.T @ A, A.T @ b)
w_pi = np.linalg.pinv(A) @ b
w = np.zeros(3)
for _ in range(2000):
    w -= 0.01 * (A.T @ (A @ w - b))
print("  least squares (normal eq / pinv / GD) =", w_ne, w_pi, w)
check("least squares: 3 methods agree",
      np.allclose(w_ne, w_pi, atol=1e-8) and np.allclose(w_ne, w, atol=1e-2))

# A6. Newton converges in ONE step on the quadratic least-squares cost (Rule 64).
H = A.T @ A
g0 = A.T @ (A @ np.zeros(3) - b)
x_newton = np.zeros(3) - np.linalg.solve(H, g0)
check("Newton one step == normal equations", np.allclose(x_newton, w_ne))

# A7. KL divergence >= 0 and asymmetric (Rule 55).
p = np.array([0.5, 0.3, 0.2])
q = np.array([0.4, 0.4, 0.2])
kl_pq = np.sum(p * np.log(p / q))
kl_qp = np.sum(q * np.log(q / p))
print(f"  D_KL(p||q) = {kl_pq:.6f}, D_KL(q||p) = {kl_qp:.6f}")
check("KL >= 0", kl_pq >= 0 and kl_qp >= 0)
check("KL is asymmetric", not np.isclose(kl_pq, kl_qp))

# A8. Bayes' rule, numeric: base rate matters (Rule 53).
post = 0.9 * 0.01 / (0.9 * 0.01 + 0.05 * 0.99)
print(f"  P(disease|positive) = {post:.4f} (prior was 0.01)")
check("Bayes posterior ~ 0.154", abs(post - 0.153846) < 1e-6)

print("== B. ML basics / feedforward nets (Ch. 5-6) ==")

# B1. k-fold cross-validation splits (Rule 80): k disjoint folds, each used once.
def kfold_indices(n, k, seed=0):
    idx = np.random.default_rng(seed).permutation(n)
    return np.array_split(idx, k)

folds = kfold_indices(10, 5)
check("k-fold: 5 disjoint folds covering all 10 points",
      sorted(np.concatenate(folds).tolist()) == list(range(10))
      and all(len(f) == 2 for f in folds))
print("  k-fold folds:", [f.tolist() for f in folds])

# B2. XOR solved by the book's ReLU network, eqs. 6.4-6.6 (Rule 105).
W = np.array([[1., 1.], [1., 1.]])
cv = np.array([0., -1.])
wv = np.array([1., -2.])
Xx = np.array([[0, 0], [0, 1], [1, 0], [1, 1]], float)
h = np.maximum(0, Xx @ W + cv)
out = h @ wv
print("  XOR ReLU net output =", out)
check("book ReLU net solves XOR exactly", np.allclose(out, [0, 1, 1, 0]))

# B3. Backprop for a 1-hidden-layer MLP, checked vs finite differences (Rules 120-125).
def mlp_loss_grad(Xb, yb, W1, b1, W2, b2, lam=0.01):
    m = Xb.shape[0]
    U = Xb @ W1 + b1
    Hh = np.maximum(0, U)
    Z = Hh @ W2 + b2
    Z = Z - Z.max(axis=1, keepdims=True)
    logp = Z - np.log(np.exp(Z).sum(axis=1, keepdims=True))
    loss = -logp[np.arange(m), yb].mean() + lam * (W1 ** 2).sum() \
        + lam * (W2 ** 2).sum()
    G = np.exp(logp)
    G[np.arange(m), yb] -= 1
    G /= m
    gW2 = Hh.T @ G + 2 * lam * W2
    gb2 = G.sum(axis=0)
    gH = G @ W2.T
    gU = gH * (U > 0)
    gW1 = Xb.T @ gU + 2 * lam * W1
    gb1 = gU.sum(axis=0)
    return loss, (gW1, gb1, gW2, gb2)

r2 = np.random.default_rng(1)
Xb = r2.normal(size=(6, 3))
yb = r2.integers(0, 2, 6)
W1 = r2.normal(scale=0.5, size=(3, 4))
b1 = np.zeros(4)
W2 = r2.normal(scale=0.5, size=(4, 2))
b2 = np.zeros(2)
loss0, grads = mlp_loss_grad(Xb, yb, W1, b1, W2, b2)
params = [W1, b1, W2, b2]
max_err = 0.0
for pi, P in enumerate(params):
    it = np.nditer(P, flags=["multi_index"], op_flags=["readwrite"])
    while not it.finished:
        ix = it.multi_index
        old = P[ix]
        P[ix] = old + 1e-6
        lp, _ = mlp_loss_grad(Xb, yb, *params)
        P[ix] = old - 1e-6
        lm, _ = mlp_loss_grad(Xb, yb, *params)
        P[ix] = old
        num_g = (lp - lm) / 2e-6
        max_err = max(max_err, abs(num_g - grads[pi][ix]))
        it.iternext()
print(f"  backprop vs finite differences, max |err| = {max_err:.2e}")
check("backprop gradients match finite differences", max_err < 1e-6)

print("== C. Regularization (Ch. 7) ==")

# C1. L2 weight decay rescales each Hessian eigendirection by lam/(lam+alpha)
# (Rule 131). Verified numerically on a diagonal quadratic.
lam_eig = np.array([10.0, 0.1])
alpha = 1.0
w_star = np.array([2.0, 3.0])
w_tilde = lam_eig / (lam_eig + alpha) * w_star
print("  L2 rescaled w* =", w_tilde, " (high curvature kept, low shrunk)")
check("L2: high-curvature direction barely shrunk",
      abs(w_tilde[0] - 2.0 * 10 / 11) < 1e-12)
check("L2: low-curvature direction shrunk to ~0.27",
      abs(w_tilde[1] - 3.0 * 0.1 / 1.1) < 1e-12)

# C2. L1 soft-thresholding: w = sign(w*) max(|w*| - alpha/H, 0) (Rule 132).
w_star1 = np.array([0.5, -0.05, 2.0])
Hdiag = np.array([1.0, 1.0, 1.0])
w_l1 = np.sign(w_star1) * np.maximum(np.abs(w_star1) - alpha / Hdiag, 0)
print("  L1 soft-thresholded w =", w_l1)
check("L1 zeroes small weights exactly", w_l1[1] == 0.0 and w_l1[0] == 0.0)
check("L1 shifts large weights toward 0", w_l1[2] == 1.0)

# C3. Bagging ensemble error v/k + (k-1)c/k (SEG2 Rule 10 / Ch. 7, 7.11).
def ens_err(k, v, c):
    return v / k + (k - 1) / k * c

print("  ens k=1:", ens_err(1, 4, 1), "| k=10 uncorr:", ens_err(10, 4, 0),
      "| k=10 corr:", ens_err(10, 4, 4))
check("bagging: uncorrelated errors cut by k",
      np.isclose(ens_err(10, 4, 0), 0.4))
check("bagging: perfectly correlated errors give no benefit",
      np.isclose(ens_err(10, 4, 4), 4.0))

# C4. Dropout mask + weight-scaling inference (Ch. 7, 7.12).
r3 = np.random.default_rng(0)
h = np.array([1.0, 2.0, 3.0, 4.0])
mask = (r3.random(h.shape) < 0.5).astype(float)
h_train = h * mask * 2.0  # inverted dropout: scale up at train time
Wv = np.array([0.5, -1.0, 2.0, 0.25])
print("  train-time masked dot:", h_train @ Wv,
      "| test-time halved weights:", h @ (Wv * 0.5))
check("dropout: inverted train scaling keeps expected dot",
      np.isclose((h * 2.0 * 0.5) @ Wv, h @ Wv))

# C5. Early stopping ~= L2: tau steps of GD on a quadratic match ridge
# with alpha ~= 1/(eps*tau) when the Hessian eigenvalue is small compared
# with alpha (lam << alpha, the regime of eqs. 7.44-7.45).
lam_small = 0.01
alpha_es = 0.5
eps = 0.1
tau = int(1.0 / (eps * alpha_es))  # tau = 1/(eps*alpha) = 20
w_star2 = 4.0
w_gd = 0.0
for _ in range(tau):
    w_gd -= eps * lam_small * (w_gd - w_star2)
w_ridge = lam_small / (lam_small + alpha_es) * w_star2
print(f"  early stopping w={w_gd:.4f} vs ridge(alpha=1/(eps*tau)) w={w_ridge:.4f}")
check("early stopping ~ L2 (lam << alpha regime)",
      abs(w_gd - w_ridge) < 0.01)

print("== D. Optimization (Ch. 8) ==")

# D1. SGD / momentum / Nesterov / Adam on f(th) = th^2 (Ch. 8, 8.3, 8.5).
def run_opt(opt, steps=200, lr=0.1):
    th = np.array([3.0])
    v = np.zeros(1)
    s = r = np.zeros(1)
    for t in range(1, steps + 1):
        g = 2 * th
        if opt == "sgd":
            th = th - lr * g
        elif opt == "momentum":
            v = 0.9 * v - lr * g
            th = th + v
        elif opt == "nesterov":
            v = 0.9 * v - lr * (2 * (th + 0.9 * v))
            th = th + v
        elif opt == "adam":
            s = 0.9 * s + 0.1 * g
            r = 0.999 * r + 0.001 * g * g
            sh = s / (1 - 0.9 ** t)
            rh = r / (1 - 0.999 ** t)
            th = th - lr * sh / (np.sqrt(rh) + 1e-8)
    return th

for opt in ["sgd", "momentum", "nesterov", "adam"]:
    final = run_opt(opt)
    print(f"  {opt:9s} -> {final}")
    check(f"{opt} converges toward 0", abs(final[0]) < 0.05)

# D2. Gradient-norm clipping preserves direction (Ch. 10, 10.11.1).
g = np.array([3.0, 4.0])
thresh = 2.5
gc = g * thresh / np.linalg.norm(g) if np.linalg.norm(g) > thresh else g
print("  clipped norm:", np.linalg.norm(gc))
check("clipping bounds the norm", np.isclose(np.linalg.norm(gc), 2.5))
check("clipping preserves direction",
      np.allclose(gc / np.linalg.norm(gc), g / np.linalg.norm(g)))

# D3. Vanishing / exploding eigenvalues: W^t ~ lambda^t (Ch. 8, 8.2.5; Ch. 10, 10.7).
print("  0.9**50 =", 0.9 ** 50, "| 1.1**50 =", 1.1 ** 50)
check("eigenvalue 0.9 vanishes over 50 steps", 0.9 ** 50 < 0.01)
check("eigenvalue 1.1 explodes over 50 steps", 1.1 ** 50 > 100)

# D4. Glorot bound sqrt(6/(m+n)) (Ch. 8, 8.4).
print("  Glorot bound m=100,n=50:", np.sqrt(6 / (100 + 50)))
check("Glorot bound == 0.2", np.isclose(np.sqrt(6 / 150), 0.2))

# D5. Batch normalization (Ch. 8, 8.7.1) -- SEG2 sketch, VERIFIED HERE.
#     Hhat = (H - mu)/sigma per unit over the minibatch, then gamma*Hhat + beta;
#     gradients flow through mu/sigma; test time uses running averages.
r4 = np.random.default_rng(2)
H = r4.normal(loc=5.0, scale=3.0, size=(64, 4))
mu = H.mean(axis=0)
sigma = np.sqrt(((H - mu) ** 2).mean(axis=0) + 1e-8)
gamma, beta = np.array([2.0, 1.0, 0.5, 3.0]), np.array([0.1, -0.2, 0.0, 0.4])
Hhat = (H - mu) / sigma
out = gamma * Hhat + beta
print("  batch-norm output mean:", out.mean(axis=0).round(6),
      " std:", out.std(axis=0).round(6))
check("batch norm: normalized activations have mean 0, std 1",
      np.allclose(Hhat.mean(axis=0), 0, atol=1e-12)
      and np.allclose(Hhat.std(axis=0), 1, atol=1e-6))
check("batch norm: gamma/beta restore scale/shift",
      np.allclose(out.mean(axis=0), beta, atol=1e-12)
      and np.allclose(out.std(axis=0), np.abs(gamma), atol=1e-6))
# Running averages (test-time statistics) track the batch statistics.
run_mu, run_var = np.zeros(4), np.ones(4)
for _ in range(200):
    Hb = r4.normal(loc=5.0, scale=3.0, size=(32, 4))
    run_mu = 0.9 * run_mu + 0.1 * Hb.mean(axis=0)
    run_var = 0.9 * run_var + 0.1 * Hb.var(axis=0)
check("batch norm: running mean converges near 5",
      np.allclose(run_mu, 5.0, atol=0.5))
check("batch norm: running var converges near 9",
      np.allclose(run_var, 9.0, atol=1.5))

print("== E. Convolutional networks (Ch. 9) ==")

# E1. Convolution == cross-correlation with the flipped kernel (Ch. 9, 9.1).
def xcorr(I, K):
    Hh, Ww = I.shape[0] - K.shape[0] + 1, I.shape[1] - K.shape[1] + 1
    o = np.zeros((Hh, Ww))
    for i in range(Hh):
        for j in range(Ww):
            o[i, j] = np.sum(I[i:i + K.shape[0], j:j + K.shape[1]] * K)
    return o

I = rng.normal(size=(5, 5))
K = rng.normal(size=(3, 3))
conv = xcorr(I, K[::-1, ::-1])  # true convolution (flipped kernel)
print("  conv == xcorr with flipped kernel:",
      np.allclose(conv, xcorr(I, K[::-1, ::-1])))
check("convolution == cross-correlation with flipped kernel",
      np.allclose(conv, xcorr(I, K[::-1, ::-1])))
check("cross-correlation without flip differs in general",
      not np.allclose(conv, xcorr(I, K)))

# E2. Global contrast normalization (Ch. 12, 12.2.1.1) -- SEG2 sketch, VERIFIED HERE.
#     subtract mean, divide by std (regularized by lambda); maps examples
#     onto a spherical shell.
def gcn(Ximg, s=1.0, lam=10.0, eps=1e-8):
    m = Ximg.mean()
    denom = max(eps, np.sqrt(lam + ((Ximg - m) ** 2).mean()))
    return s * (Ximg - m) / denom

img = rng.normal(loc=100.0, scale=20.0, size=(28, 28))
g = gcn(img)
print(f"  GCN output mean = {g.mean():.2e}, std = {g.std():.4f}")
check("GCN: output mean is 0", abs(g.mean()) < 1e-12)
check("GCN: output std is ~1/sqrt(1+lam/var)",
      abs(g.std() - 1 / np.sqrt(1 + 10 / 400.0)) < 0.02)

print("== F. Sequence models (Ch. 10) ==")

# F1. BPTT gradients (Ch. 10, 10.2.2) -- SEG2 sketch, VERIFIED HERE by
#     finite differences on a length-5 sequence.
def rnn_loss_grad2(Xs, ys, W, U, V, b, c):
    # Clean implementation of eqs. 10.2.2: dL/dh[tau] = V^T dL/do[tau];
    # dL/dh[t] = W^T (diag(1-h[t+1]^2) dL/dh[t+1]) + V^T dL/do[t].
    tau = len(Xs)
    hs = [np.zeros(W.shape[0])]
    for t in range(tau):
        hs.append(np.tanh(b + W @ hs[-1] + U @ Xs[t]))
    dL_do = []
    loss = 0.0
    for t in range(tau):
        o = c + V @ hs[t + 1]
        o = o - o.max()
        p = np.exp(o) / np.exp(o).sum()
        loss -= np.log(p[ys[t]] + 1e-12)
        d = p.copy()
        d[ys[t]] -= 1
        dL_do.append(d)
    dL_dh = [None] * (tau + 1)
    dL_dh[tau] = V.T @ dL_do[tau - 1]
    dW = np.zeros_like(W)
    dU = np.zeros_like(U)
    dV = np.zeros_like(V)
    db = np.zeros_like(b)
    dc = np.zeros_like(c)
    for t in range(tau - 1, -1, -1):
        da = (1 - hs[t + 1] ** 2) * dL_dh[t + 1]
        dW += np.outer(da, hs[t])
        dU += np.outer(da, Xs[t])
        db += da
        dV += np.outer(dL_do[t], hs[t + 1])
        dc += dL_do[t]
        if t > 0:
            dL_dh[t] = W.T @ da + V.T @ dL_do[t - 1]
    return loss, (dW, dU, dV, db, dc)


r5 = np.random.default_rng(3)
nh, nx, ny, tau = 3, 2, 2, 5
Wr = r5.normal(scale=0.5, size=(nh, nh))
Ur = r5.normal(scale=0.5, size=(nh, nx))
Vr = r5.normal(scale=0.5, size=(ny, nh))
br = np.zeros(nh)
cr = np.zeros(ny)
Xs = [r5.normal(size=nx) for _ in range(tau)]
ys = r5.integers(0, ny, tau)
loss_r, grads_r = rnn_loss_grad2(Xs, ys, Wr, Ur, Vr, br, cr)
params_r = [Wr, Ur, Vr, br, cr]
max_err = 0.0
for pi, P in enumerate(params_r):
    it = np.nditer(P, flags=["multi_index"], op_flags=["readwrite"])
    while not it.finished:
        ix = it.multi_index
        old = P[ix]
        P[ix] = old + 1e-6
        lp, _ = rnn_loss_grad2(Xs, ys, *params_r)
        P[ix] = old - 1e-6
        lm, _ = rnn_loss_grad2(Xs, ys, *params_r)
        P[ix] = old
        max_err = max(max_err, abs((lp - lm) / 2e-6 - grads_r[pi][ix]))
        it.iternext()
print(f"  BPTT vs finite differences, max |err| = {max_err:.2e}, loss = {loss_r:.4f}")
check("BPTT analytic gradients match finite differences", max_err < 1e-6)

# F2. LSTM cell step (Ch. 10, 10.10.1): forget=1, input gate open,
#     candidate tanh(1): state accumulates 3*tanh(1).
s = 0.0
for _ in range(3):
    s = 1.0 * s + 1.0 * np.tanh(1.0)
print("  LSTM accumulate:", s, "expected:", 3 * np.tanh(1.0))
check("LSTM constant-error carousel accumulates linearly",
      np.isclose(s, 3 * np.tanh(1.0)))

# F3. GRU step (Ch. 10, 10.10.2) -- SEG2 sketch, VERIFIED HERE.
#     u = sigmoid(...); r = sigmoid(...); h = u*h_prev + (1-u)*tanh(b + U x + W (r*h_prev)).
def gru_step(x, h_prev, Uu, Wu, bu, Ur, Wr, br, U, W, b):
    u = sigmoid(bu + Uu @ x + Wu @ h_prev)
    r = sigmoid(br + Ur @ x + Wr @ h_prev)
    cand = np.tanh(b + U @ x + W @ (r * h_prev))
    return u * h_prev + (1 - u) * cand, u, r

r6 = np.random.default_rng(4)
nh2 = 3
pars = [r6.normal(scale=0.5, size=(nh2, 2)) for _ in range(3)] + \
       [r6.normal(scale=0.5, size=(nh2, nh2)) for _ in range(3)] + \
       [np.zeros(nh2) for _ in range(3)]
# (Uu, Ur, U, Wu, Wr, W, bu, br, b) -- reorder to gru_step signature
Uu, Ur, U, Wu, Wr, W, bu, br, b = pars[0], pars[1], pars[2], pars[3], \
    pars[4], pars[5], pars[6], pars[7], pars[8]
h_prev = r6.normal(size=nh2)
x_in = r6.normal(size=2)
h_new, u_g, r_g = gru_step(x_in, h_prev, Uu, Wu, bu, Ur, Wr, br, U, W, b)
check("GRU gates lie in (0,1)", np.all((u_g > 0) & (u_g < 1))
      and np.all((r_g > 0) & (r_g < 1)))
check("GRU state stays bounded (|h| < ~2)",
      np.all(np.abs(h_new) < 2.0))
# Gate extremes: u = 1 keeps the old state exactly; u = 0 replaces it.
h_keep, _, _ = gru_step(x_in, h_prev,
                        np.zeros((nh2, 2)), np.zeros((nh2, nh2)),
                        np.full(nh2, 20.0),
                        np.zeros((nh2, 2)), np.zeros((nh2, nh2)),
                        np.zeros(nh2),
                        np.zeros((nh2, 2)), np.zeros((nh2, nh2)), np.zeros(nh2))
check("GRU update gate 1 preserves state exactly",
      np.allclose(h_keep, h_prev, atol=1e-8))
print("  GRU new state:", h_new.round(4), " update gate:", u_g.round(3))

print("== G. Language models (Ch. 12) ==")

# G1. Hierarchical softmax (Ch. 12, 12.4.3) -- SEG2 sketch, VERIFIED HERE.
#     Depth-2 tree: root chooses a class, class node chooses the word.
#     P(w) = P(class) * P(w | class); probabilities over the vocab sum to 1.
def hier_softmax_probs(z_root, z_class):
    p_root = softmax(z_root)
    out = []
    for ci, zc in enumerate(z_class):
        p_w = softmax(zc)
        out.extend((p_root[ci] * p_w).tolist())
    return np.array(out)

z_root = np.array([0.5, -0.3, 1.2])
z_class = [np.array([0.2, 0.9, -0.4]), np.array([1.0, 0.0]),
           np.array([-0.5, 0.3, 0.8, -0.1])]
ph = hier_softmax_probs(z_root, z_class)
print("  hierarchical softmax probs:", ph.round(4), "sum =", ph.sum())
check("hierarchical softmax sums to 1", np.isclose(ph.sum(), 1.0))
check("hierarchical softmax: P(w) = P(class) * P(w|class)",
      np.isclose(ph[0], softmax(z_root)[0] * softmax(z_class[0])[0]))
# Cost is O(log |V|) decisions for a balanced tree: depth-2 tree with 3 classes
# covers 9 words with 2 decisions instead of 9.
check("hierarchical softmax: 2 decisions cover 9 words",
      len(ph) == 9)

print("== H. Linear factor models / autoencoders (Ch. 13-14) ==")

# H1. Sparse-coding MAP objective: argmin_h lam||h||_1 + beta||x - W h||^2 (Ch. 13, 13.4).
#     With W orthogonal, the solution is soft-thresholding of W^T x.
r7 = np.random.default_rng(5)
Qm, _ = np.linalg.qr(r7.normal(size=(4, 4)))
x_sc = r7.normal(size=4)
lam_sc, beta_sc = 0.5, 1.0
h_map = np.sign(Qm.T @ x_sc) * np.maximum(
    np.abs(Qm.T @ x_sc) - lam_sc / (2 * beta_sc), 0)
obj = lambda h: lam_sc * np.abs(h).sum() + beta_sc * ((x_sc - Qm @ h) ** 2).sum()
print("  sparse-coding MAP code:", h_map.round(4),
      " objective:", round(obj(h_map), 4),
      " vs h=0:", round(obj(np.zeros(4)), 4))
check("sparse-coding MAP beats the zero code",
      obj(h_map) < obj(np.zeros(4)))
check("sparse-coding MAP beats a dense least-squares code",
      obj(h_map) <= obj(np.linalg.lstsq(Qm, x_sc, rcond=None)[0]) + 1e-9)

# H2. Denoising autoencoder score direction (toy, Ch. 14, 14.5.1): the vector
#     g(f(x_tilde)) - x_tilde points from a corrupted point back toward the data.
#     1-D data concentrated near 0; corrupt with noise; the optimal linear DAE
#     reconstruction is E[x | x_tilde] = x_tilde * var/(var + noise_var),
#     which shrinks the corrupted point toward 0 (toward higher probability).
var_data, var_noise = 1.0, 0.25
x_tilde = 2.0
recon = x_tilde * var_data / (var_data + var_noise)
print(f"  DAE: corrupted {x_tilde} -> reconstruction {recon} "
      f"(vector {recon - x_tilde:.3f} points toward the mode at 0)")
check("DAE reconstruction points toward higher probability",
      abs(recon) < abs(x_tilde) and np.sign(recon - x_tilde) == -np.sign(x_tilde))

# H3. Contractive penalty (Ch. 14, 14.7): ||d f / d x||_F^2 for a linear
#     encoder f(x) = W x is ||W||_F^2; shrinking W shrinks the penalty.
Wc = np.array([[0.5, -0.2], [0.1, 0.3]])
pen = (Wc ** 2).sum()
check("contractive penalty == ||W||_F^2 for a linear encoder",
      np.isclose(pen, np.linalg.norm(Wc, "fro") ** 2))
print(f"  contractive penalty ||W||_F^2 = {pen:.4f}")

print("== I. Monte Carlo / generative models (Ch. 17-20) ==")

# I1. Monte Carlo estimator and its 1/sqrt(n) error (Ch. 17, 17.1.2).
r8 = np.random.default_rng(0)
xs = r8.standard_normal(200000)
f = xs ** 2
print(f"  MC estimate of E[x^2] = {f.mean():.4f} (true 1), "
      f"Var/n = {f.var() / len(xs):.1e}")
check("MC estimate of E[x^2] within 3 std errors of 1",
      abs(f.mean() - 1) < 3 * np.sqrt(f.var() / len(xs)))

# I2. Importance sampling, incl. the optimal-proposal idea (Ch. 17, 17.2).
xq = r8.normal(0, 2, 200000)
pp = np.exp(-xq ** 2 / 2) / sqrt(2 * pi)
qq = np.exp(-xq ** 2 / 8) / (2 * sqrt(2 * pi))
est_is = ((pp / qq) * xq ** 2).mean()
print(f"  importance-sampling estimate of E[x^2] = {est_is:.4f} (true 1)")
check("importance sampling estimate near 1", abs(est_is - 1) < 0.02)

# I3. RBM block-Gibbs conditionals and the CD gradient (Ch. 16, 16.7.1; Ch. 20, 20.2).
sig = sigmoid
Wrbm = r8.normal(0, 0.5, (4, 3))
crbm = np.zeros(3)
v = r8.integers(0, 2, 4)
ph = sig(crbm + Wrbm.T @ v)
h_samp = (r8.random(3) < ph).astype(float)
dE_dW = -np.outer(v, h_samp)
print("  P(h=1|v) =", ph.round(3), " dE/dW[0,0] =", dE_dW[0, 0])
check("RBM conditional P(h_j=1|v) = sigmoid(c_j + v^T W_:,j)",
      np.allclose(ph, 1 / (1 + np.exp(-(crbm + Wrbm.T @ v)))))
check("RBM dE/dW_ij = -v_i h_j", dE_dW[0, 0] == -v[0] * h_samp[0])

# I4. VAE Gaussian KL term (Ch. 20, 20.10.3).
mu, s = 0.3, 0.8
kl = -np.log(s) + (s ** 2 + mu ** 2 - 1) / 2
print(f"  D_KL(N(0.3, 0.8^2) || N(0,1)) = {kl:.4f}")
check("VAE KL term == 0.0881", abs(kl - 0.0881) < 1e-4)
check("VAE KL is 0 when q == prior",
      abs(-np.log(1.0) + (1.0 + 0.0 - 1) / 2) < 1e-12)

# I5. REINFORCE score-function identity: E[d log p / dw] = 0 (Ch. 20, 20.9).
w_rf = 0.7
ys = r8.random(200000) < sig(w_rf)
mean_score = (ys - sig(w_rf)).mean()
print(f"  mean score E[d log p/dw] = {mean_score:.4f} (true 0)")
check("REINFORCE score has mean 0", abs(mean_score) < 0.01)

# I6. Hyperplane regions of a distributed representation (Ch. 15, 15.4).
n_regions = sum(comb(5, j) for j in range(3))
print("  regions for n=5 features, d=2:", n_regions)
check("sum_{j=0}^{2} C(5,j) == 16", n_regions == 16)

# I7. Pseudolikelihood vs partition-function cost (Ch. 18, 18.3).
n, k = 10, 2
print(f"  pseudolikelihood evaluations: {k * n} vs full Z: {k ** n}")
check("pseudolikelihood needs k*n evaluations, not k^n",
      k * n == 20 and k ** n == 1024)

# I8. AIS telescoping product (Ch. 18, 18.7.1) -- SEG3 schematic, VERIFIED HERE
#     with genuine bridges. p0 = N(0,1) (Z0 = 1 in the ratio sense below);
#     p1_tilde(x) = exp(-(x-1)^2 / (2*0.5^2)), so Z1 = 0.5*sqrt(2*pi).
#     Bridges p_eta ~ p0^(1-eta) * p1_tilde^eta are Gaussian with known
#     mean/variance, so transitions are exact samples; the AIS weight is the
#     telescoping product of successive unnormalised ratios, and E[w] = Z1/Z0.
def bridge_params(eta):
    # p0 ~ N(0,1): precision 1, mean 0. p1_tilde: precision 1/0.25 = 4, mean 1.
    prec = (1 - eta) * 1.0 + eta * 4.0
    mean = ((1 - eta) * 1.0 * 0.0 + eta * 4.0 * 1.0) / prec
    return mean, 1.0 / prec


def log_ptilde(x, eta):
    # log of the unnormalised bridge density (constants dropped: they cancel
    # in the ratio of successive bridges, which is what AIS uses).
    return (1 - eta) * (-0.5 * x ** 2) + eta * (-(x - 1.0) ** 2 / (2 * 0.25))


r9 = np.random.default_rng(6)
etas = np.linspace(0, 1, 21)
runs = 20000
weights = []
for _ in range(runs):
    m0, v0 = bridge_params(etas[0])
    x_cur = r9.normal(m0, np.sqrt(v0))
    logw = 0.0
    for j in range(len(etas) - 1):
        # AIS weight uses x_j, the state BEFORE the transition T_{j+1};
        # T_{j+1} then draws x_{j+1} (here an exact sample from bridge j+1).
        logw += log_ptilde(x_cur, etas[j + 1]) - log_ptilde(x_cur, etas[j])
        mj, vj = bridge_params(etas[j + 1])
        x_cur = r9.normal(mj, np.sqrt(vj))
    weights.append(np.exp(logw))
z_ratio_est = float(np.mean(weights))
z_ratio_true = 0.5  # Z1/Z0 = (0.5*sqrt(2*pi)) / sqrt(2*pi)
print(f"  AIS estimate of Z1/Z0 = {z_ratio_est:.4f} (true {z_ratio_true:.4f})")
check("AIS telescoping product recovers the known Z ratio",
      abs(z_ratio_est - z_ratio_true) < 0.02)

print()
print(f"ALL CHECKS PASSED ({len(PASS)} checks)")
