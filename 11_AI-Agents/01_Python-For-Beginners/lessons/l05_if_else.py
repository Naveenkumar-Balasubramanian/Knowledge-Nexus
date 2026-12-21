"""Lesson 05 - decisions with if / elif / else.

Indentation (4 spaces) is how Python knows which lines belong to the if.
"""
temperature = 31

if temperature > 35:
    print("Very hot")
elif temperature > 25:          # checked only if the first condition was False
    print("Warm")               # <- this one runs
elif temperature > 15:
    print("Mild")
else:
    print("Cold")

# Combine conditions
speed, limit = 72, 60
if speed > limit and speed - limit > 10:
    print("Big fine")

# One-line "conditional expression"
status = "adult" if 30 >= 18 else "minor"
print(status)

# match (Python 3.10+): compare one value against many patterns
command = "stop"
match command:
    case "start":
        print("Starting")
    case "stop" | "halt":
        print("Stopping")
    case _:
        print("Unknown command")

# Truthiness: empty string/list/0/None count as False
name = ""
if not name:
    print("Name is empty")
# EXERCISE: given marks = 72, print grade A (>=90), B (>=75), C (>=50) or F.
