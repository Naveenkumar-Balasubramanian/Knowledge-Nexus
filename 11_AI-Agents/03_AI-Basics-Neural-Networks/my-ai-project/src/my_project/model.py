"""model.py - the network definition: inputs -> hidden layer -> fault probability.

Values that matter (configs/train.yaml -> model.*):
  hidden_units  number of neurons in the hidden layer (capacity)
  activation    relu or tanh (the non-linearity)
  init_scale    size of the random starting weights
Learned parameters (saved in models/model.npz): W1, b1, W2, b2.
"""
import numpy as np


class MLP:
    def __init__(self, n_in: int, hidden: int, activation: str = "relu", init_scale: float = 0.5, seed: int = 0):
        rng = np.random.default_rng(seed)
        self.W1 = rng.normal(0, init_scale / np.sqrt(n_in), (n_in, hidden))
        self.b1 = np.zeros(hidden)
        self.W2 = rng.normal(0, init_scale / np.sqrt(hidden), (hidden, 1))
        self.b2 = np.zeros(1)
        self.activation = activation

    # --- forward pass -------------------------------------------------------
    def _act(self, z):
        return np.maximum(0, z) if self.activation == "relu" else np.tanh(z)

    def _act_grad(self, z, a):
        return (z > 0).astype(float) if self.activation == "relu" else 1 - a ** 2

    def forward(self, x: np.ndarray) -> np.ndarray:
        self.x = x
        self.z1 = x @ self.W1 + self.b1
        self.h = self._act(self.z1)
        z2 = self.h @ self.W2 + self.b2
        self.p = 1 / (1 + np.exp(-np.clip(z2, -30, 30)))
        return self.p.ravel()                          # probability of "fault"

    # --- backward pass and update ------------------------------------------
    def backward(self, y: np.ndarray, l2: float) -> None:
        n = len(y)
        dz2 = (self.p - y.reshape(-1, 1)) / n          # sigmoid + binary cross-entropy
        self.dW2 = self.h.T @ dz2 + l2 * self.W2
        self.db2 = dz2.sum(axis=0)
        dz1 = (dz2 @ self.W2.T) * self._act_grad(self.z1, self.h)
        self.dW1 = self.x.T @ dz1 + l2 * self.W1
        self.db1 = dz1.sum(axis=0)

    def step(self, lr: float) -> None:
        for name in ("W1", "b1", "W2", "b2"):
            setattr(self, name, getattr(self, name) - lr * getattr(self, "d" + name))

    def n_parameters(self) -> int:
        return self.W1.size + self.b1.size + self.W2.size + self.b2.size


def bce_loss(p: np.ndarray, y: np.ndarray) -> float:
    eps = 1e-9
    return float(-np.mean(y * np.log(p + eps) + (1 - y) * np.log(1 - p + eps)))
