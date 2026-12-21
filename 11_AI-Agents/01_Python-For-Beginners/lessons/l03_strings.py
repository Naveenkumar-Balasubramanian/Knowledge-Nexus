"""Lesson 03 - strings (text)."""
s = "Python is fun"

#   P  y  t  h  o  n     i  s     f  u  n
#   0  1  2  3  4  5  6  7  8  9 10 11 12      <- index from the start
# -13            ...                  -2 -1    <- index from the end
print(s[0], s[-1])           # first and last character
print(s[0:6])                # slice: from 0 up to (not including) 6 -> "Python"
print(s[7:])                 # from 7 to the end
print(s[::-1])               # reversed
print(len(s))                # length = 13

# Useful methods (they return NEW strings: strings can't be changed in place)
print(s.upper(), s.lower(), s.title())
print(s.replace("fun", "powerful"))
print(s.split())             # ['Python', 'is', 'fun']
print("-".join(["a", "b", "c"]))
print("  padded  ".strip() + "|")
print(s.startswith("Py"), "is" in s, s.find("fun"), s.count("n"))

# Formatting numbers inside f-strings
price = 1234.5678
print(f"{price:.2f}  {price:,.1f}  {42:05d}  {0.256:.1%}")

# Multi-line strings and escape characters
poem = """line one
line two"""
print(poem)
print("Tab:\tend   Quote: \"hi\"   Backslash: \\")
# EXERCISE: ask for nothing, just take "naveenkumar balasubramanian" and print it in Title Case
# and how many letters 'a' it has.
