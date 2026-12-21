"""Lesson 02 - numbers and operators."""
x, y = 17, 5
print("x + y  =", x + y)     # 22  add
print("x - y  =", x - y)     # 12  subtract
print("x * y  =", x * y)     # 85  multiply
print("x / y  =", x / y)     # 3.4 divide -> always a float
print("x // y =", x // y)    # 3   whole-number division (floor)
print("x % y  =", x % y)     # 2   remainder (modulo)
print("x ** y =", x ** y)    # 1419857  power

# Order of operations: ** first, then * / // %, then + -   (use brackets to be clear)
print(2 + 3 * 4, (2 + 3) * 4)

# Short-hand updates
count = 0
count += 1      # same as count = count + 1
count *= 10
print("count =", count)

# Comparison operators give True/False
print(x > y, x == 17, x != y, 3 <= 3)

# Logical operators: and, or, not
print(x > 10 and y > 10, x > 10 or y > 10, not (x > 10))

# Floats are approximate! Use round() or math.isclose()
import math
print(0.1 + 0.2, round(0.1 + 0.2, 2), math.isclose(0.1 + 0.2, 0.3))

# Big integers are fine in Python
print(2 ** 100)
# EXERCISE: compute the area of a circle with radius 3 (use math.pi).
