"""Lesson 22 - NumPy: the bridge from Python to AI.

Neural networks are just arrays of numbers multiplied together. NumPy makes that fast.
pip install numpy
"""
import numpy as np

a = np.array([1, 2, 3])
b = np.array([10, 20, 30])
print(a + b, a * b, a * 2)           # element-wise maths, no loop needed

m = np.arange(6).reshape(2, 3)       # a 2 x 3 matrix
print(m, m.shape, m.T.shape)         # .T = transpose
print(m.sum(), m.sum(axis=0), m.mean(axis=1))
print(m[1, 2], m[:, 0])              # row 1 col 2; all rows of column 0

# Matrix multiplication with @  -- this is one layer of a neural network
x = np.array([[0.5, -1.0]])          # 1 input example, 2 features
W = np.array([[0.2, 0.8, -0.5],
              [0.4, -0.1, 0.3]])     # 2 inputs -> 3 neurons
bias = np.zeros(3)
z = x @ W + bias
print("layer output:", z, "after ReLU:", np.maximum(0, z))

rng = np.random.default_rng(0)
print(rng.normal(0, 1, size=3).round(3))
# NEXT: open ../../02_AI-Basics-Neural-Networks and run nn_from_scratch.py
