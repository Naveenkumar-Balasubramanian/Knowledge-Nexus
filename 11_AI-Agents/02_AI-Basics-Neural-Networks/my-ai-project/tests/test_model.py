"""Model tests: shapes, probabilities in [0, 1], gradients correct, can learn."""
import numpy as np

from my_project.model import MLP, bce_loss


def test_output_shape_and_range():
    m = MLP(n_in=6, hidden=16, seed=1)
    p = m.forward(np.random.default_rng(0).normal(size=(10, 6)))
    assert p.shape == (10,)
    assert ((p >= 0) & (p <= 1)).all()


def test_gradient_matches_numerical():
    rng = np.random.default_rng(0)
    x, y = rng.normal(size=(8, 3)), rng.integers(0, 2, 8).astype(float)
    m = MLP(3, 4, activation="tanh", seed=2)
    m.forward(x)
    m.backward(y, l2=0.0)
    eps, i, j = 1e-6, 1, 2
    m.W1[i, j] += eps
    lp = bce_loss(m.forward(x), y)
    m.W1[i, j] -= 2 * eps
    lm = bce_loss(m.forward(x), y)
    m.W1[i, j] += eps
    assert abs((lp - lm) / (2 * eps) - m.dW1[i, j]) < 1e-6


def test_learns_a_simple_rule():
    rng = np.random.default_rng(3)
    x = rng.normal(size=(300, 2))
    y = (x[:, 0] + x[:, 1] > 0).astype(float)
    m = MLP(2, 8, seed=3)
    for _ in range(300):
        m.forward(x)
        m.backward(y, 0.0)
        m.step(0.5)
    assert ((m.forward(x) > 0.5) == y).mean() > 0.95
