"""Lesson 01 - print, variables and the basic types.

A variable is a NAME (label) that points to a VALUE (object) in memory.
"""
# print() shows something on the screen
print("Hello, Python!")

# Variables: name = value   (no type declaration needed)
age = 30                 # int   (whole number)
height = 1.75            # float (decimal number)
name = "Naveen"          # str   (text)
is_engineer = True       # bool  (True / False)
nothing = None           # NoneType (no value yet)

print(name, "is", age, "years old")
print(type(age), type(height), type(name), type(is_engineer), type(nothing))

# f-strings put variables inside text (put f before the quotes)
print(f"{name} is {age} years old and {height} m tall")

# A variable can point to a new value at any time
age = age + 1
print("Next year:", age)

# Several at once, and swapping without a temp variable
a, b = 1, 2
a, b = b, a
print("a =", a, "b =", b)

# Naming rules: letters, digits, _ ; cannot start with a digit; case matters
my_value = 10
My_Value = 20            # a different variable!
print(my_value, My_Value)

# Comments start with #. Python ignores them.
# EXERCISE: make variables for your city and favourite number and print one f-string with both.
