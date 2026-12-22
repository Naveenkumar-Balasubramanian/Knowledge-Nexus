#!/usr/bin/env python3
"""
nn_from_scratch.py - a complete neural network in ~100 lines of NumPy, no ML library.

It learns XOR (the classic problem a single neuron cannot solve) and prints every
step of training so you can see forward pass, loss, backpropagation and gradient descent.

Run:
  pip install numpy
  python3 nn_from_scratch.py               # train on XOR
  python3 nn_from_scratch.py --explain     # also print one full forward/backward pass by hand
  python3 nn_from_scratch.py --hidden 2 --lr 0.5 --epochs 5000 --seed 1

Network:  2 inputs -> hidden layer (tanh) -> 1 output (sigmoid)
Loss:     binary cross-entropy
Training: full-batch gradient descent
"""
import argparse

import numpy as np

# ---------------------------------------------------------------- data (XOR)
X = np.array([[0, 0], [0, 1], [1, 0], [1, 1]], dtype=float)   # 4 examples, 2 features
Y = np.array([[0], [1], [1], [0]], dtype=float)                # label: 1 if inputs differ


# ---------------------------------------------------------------- building blocks
def sigmoid(z):
    return 1.0 / (1.0 + np.exp(-z))


def bce_loss(p, y):
    """Binary cross-entropy: small when p is close to y."""
    eps = 1e-9
    return float(-np.mean(y * np.log(p + eps) + (1 - y) * np.log(1 - p + eps)))


class TinyNet:
    def __init__(self, n_in=2, n_hidden=4, n_out=1, seed=0):
        rng = np.random.default_rng(seed)
        # Weights start small and random so neurons learn different things.
        self.W1 = rng.normal(0, 1.0, (n_in, n_hidden))
        self.b1 = np.zeros((1, n_hidden))
        self.W2 = rng.normal(0, 1.0, (n_hidden, n_out))
        self.b2 = np.zeros((1, n_out))

    def forward(self, x):
        """Forward pass: inputs -> weighted sums -> activations -> prediction."""
        self.x = x
        self.z1 = x @ self.W1 + self.b1          # hidden weighted sum
        self.h = np.tanh(self.z1)                # hidden activation
        self.z2 = self.h @ self.W2 + self.b2     # output weighted sum
        self.p = sigmoid(self.z2)                # probability of class 1
        return self.p

    def backward(self, y):
        """Backpropagation: chain rule from the loss back to every weight."""
        n = y.shape[0]
        dz2 = (self.p - y) / n                   # dLoss/dz2 for sigmoid + cross-entropy
        self.dW2 = self.h.T @ dz2
        self.db2 = dz2.sum(axis=0, keepdims=True)
        dh = dz2 @ self.W2.T                     # error sent back to the hidden layer
        dz1 = dh * (1 - self.h ** 2)             # tanh'(z) = 1 - tanh(z)^2
        self.dW1 = self.x.T @ dz1
        self.db1 = dz1.sum(axis=0, keepdims=True)

    def step(self, lr):
        """Gradient descent: move each weight a little against its gradient."""
        for name in ("W1", "b1", "W2", "b2"):
            setattr(self, name, getattr(self, name) - lr * getattr(self, "d" + name))


def gradient_check(net, x, y, eps=1e-5):
    """Compare backprop gradients with numerical ones: proves the maths is right."""
    net.forward(x)
    net.backward(y)
    worst = 0.0
    for name in ("W1", "b1", "W2", "b2"):
        W, dW = getattr(net, name), getattr(net, "d" + name)
        for idx in np.ndindex(W.shape):
            old = W[idx]
            W[idx] = old + eps
            lp = bce_loss(net.forward(x), y)
            W[idx] = old - eps
            lm = bce_loss(net.forward(x), y)
            W[idx] = old
            num = (lp - lm) / (2 * eps)
            worst = max(worst, abs(num - dW[idx]) / max(1e-8, abs(num) + abs(dW[idx])))
    return worst


def explain_one_example(net):
    x, y = X[1:2], Y[1:2]
    p = net.forward(x)
    print("\n--- One example by hand: x = [0, 1], label y = 1 ---")
    print("hidden weighted sum z1 = x @ W1 + b1 =", np.round(net.z1, 3))
    print("hidden activation  h  = tanh(z1)     =", np.round(net.h, 3))
    print("output weighted sum z2 = h @ W2 + b2 =", np.round(net.z2, 3))
    print("prediction p = sigmoid(z2)           =", np.round(p, 3))
    print("loss = -log(p) for y=1               =", round(bce_loss(p, y), 4))
    net.backward(y)
    print("gradient dLoss/dW2 (how to change W2) =", np.round(net.dW2.ravel(), 3))
    print("--- end ---\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--hidden", type=int, default=4)
    ap.add_argument("--lr", type=float, default=0.5, help="learning rate")
    ap.add_argument("--epochs", type=int, default=3000)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--explain", action="store_true")
    a = ap.parse_args()

    net = TinyNet(n_hidden=a.hidden, seed=a.seed)
    print(f"Network 2 -> {a.hidden} (tanh) -> 1 (sigmoid), "
          f"{net.W1.size + net.b1.size + net.W2.size + net.b2.size} trainable parameters")
    print(f"Gradient check (should be < 1e-6): {gradient_check(net, X, Y):.2e}")
    if a.explain:
        explain_one_example(net)

    print("\nepoch   loss     predictions for [00, 01, 10, 11]")
    for epoch in range(a.epochs + 1):
        p = net.forward(X)              # 1. forward
        loss = bce_loss(p, Y)           # 2. loss
        net.backward(Y)                 # 3. backward
        net.step(a.lr)                  # 4. update
        if epoch % max(1, a.epochs // 10) == 0:
            print(f"{epoch:5d}   {loss:.4f}   {np.round(p.ravel(), 3)}")

    p = net.forward(X)
    acc = float(((p > 0.5) == Y).mean())
    print(f"\nFinal accuracy: {acc * 100:.0f}%  (target [0, 1, 1, 0], got {(p > 0.5).astype(int).ravel()})")
    if acc < 1.0:
        print("Not solved: try another --seed, more --epochs or more --hidden units.")


if __name__ == "__main__":
    main()
