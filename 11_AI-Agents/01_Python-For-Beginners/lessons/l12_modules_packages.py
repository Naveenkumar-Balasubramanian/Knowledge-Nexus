"""Lesson 12 - modules, packages and pip.

module  = one .py file           (math, random, your own helper.py)
package = a folder of modules    (numpy, requests)
pip     = the tool that downloads packages:   pip install numpy
"""
import math                      # whole module
import random as rnd             # with a short name
from datetime import date        # one thing from a module
from pathlib import Path

print(math.sqrt(16), math.pi)
rnd.seed(1)
print(rnd.randint(1, 6), rnd.choice(["CAN", "LIN"]))
print(date.today().year >= 2024)
print(Path(__file__).name)

# Your own module: make helper.py next to this file with def hello(): ...
# then:  from helper import hello

# Code under this "if" runs only when the file is run directly, not when imported
if __name__ == "__main__":
    print("Run directly")

# Check whether an optional package is installed
try:
    import numpy as np
    print("numpy", np.__version__, "is installed")
except ImportError:
    print("numpy is not installed:  pip install numpy")
# EXERCISE: use the statistics module to print the mean and median of [3, 7, 7, 2, 9].
