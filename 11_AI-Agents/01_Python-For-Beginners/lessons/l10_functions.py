"""Lesson 10 - functions: name a block of code, give it inputs, get an output.

        inputs (arguments)          output (return value)
   2, 3 ───────────────►  add()  ───────────────► 5
"""


def add(a, b):
    """Return the sum of a and b. (This text is a docstring.)"""
    return a + b


print(add(2, 3))


def greet(name, greeting="Hello"):     # default value
    return f"{greeting}, {name}!"


print(greet("Asha"))
print(greet("Ravi", greeting="Vanakkam"))   # keyword argument


def stats(*numbers):                   # any number of positional arguments
    return len(numbers), sum(numbers) / len(numbers)


print(stats(4, 8, 6))


def describe(**info):                  # any number of keyword arguments -> dict
    for k, v in info.items():
        print(f"  {k}: {v}")


describe(chip="QCS6490", cores=8)


# Scope: variables made inside a function stay inside
total = 100


def change():
    total = 5          # a NEW local variable, the outer one is untouched
    return total


print(change(), total)


# Functions are values: you can pass them around
def apply(func, value):
    return func(value)


print(apply(str.upper, "can bus"), apply(len, "hello"))

# Type hints document what goes in and out (Python does not enforce them)
def area(width: float, height: float) -> float:
    return width * height


print(area(2.5, 4))
# EXERCISE: write is_even(n) that returns True/False, and celsius_to_f(c).
