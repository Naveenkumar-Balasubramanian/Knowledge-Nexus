"""Lesson 04 - reading input and converting between types.

input() always returns a STRING. Convert it with int(), float(), str(), bool().
Run in a terminal to type your own answer. If there is no keyboard (tests), a default is used.
"""
import sys


def ask(prompt, default):
    if not sys.stdin.isatty():          # no human at the keyboard -> use the default
        print(prompt + default)
        return default
    return input(prompt) or default


text = ask("How old are you? ", "30")
age = int(text)                         # "30" -> 30
print("In 10 years you will be", age + 10)

price = float("19.99")                  # str -> float
print(price * 2)
print(str(42) + " is now text")         # int -> str
print(int(3.99))                        # float -> int cuts off the decimals: 3
print(bool(0), bool(1), bool(""), bool("x"), bool([]))   # empty things are False

# Converting bad text raises an error - handle it (see lesson 14)
try:
    int("hello")
except ValueError as e:
    print("Cannot convert:", e)
# EXERCISE: ask for two numbers and print their sum and average.
