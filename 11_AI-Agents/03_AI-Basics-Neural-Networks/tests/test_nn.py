"""Run with:  python3 -m pytest -q   (from the 03_AI-Basics-Neural-Networks folder)"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import numpy as np  # noqa: E402
import nn_from_scratch as nn  # noqa: E402


def test_gradients_match_numerical():
    net = nn.TinyNet(seed=3)
    assert nn.gradient_check(net, nn.X, nn.Y) < 1e-6


def test_learns_xor():
    net = nn.TinyNet(seed=1)
    for _ in range(3000):
        net.forward(nn.X)
        net.backward(nn.Y)
        net.step(0.5)
    assert ((net.forward(nn.X) > 0.5) == nn.Y).all()


def test_one_hidden_unit_cannot_solve_xor():
    net = nn.TinyNet(n_hidden=1, seed=1)
    for _ in range(3000):
        net.forward(nn.X)
        net.backward(nn.Y)
        net.step(0.5)
    assert not ((net.forward(nn.X) > 0.5) == nn.Y).all()
