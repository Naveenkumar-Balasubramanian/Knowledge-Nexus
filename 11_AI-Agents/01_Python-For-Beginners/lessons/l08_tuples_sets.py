"""Lesson 08 - tuples (fixed) and sets (unique, unordered)."""
# Tuple: like a list but cannot be changed (immutable). Use for fixed records.
point = (3, 4)
x, y = point                    # unpacking
print(point, x, y, len(point))
try:
    point[0] = 10
except TypeError as e:
    print("Tuples cannot change:", e)

# Functions often return tuples
def min_max(values):
    return min(values), max(values)

lo, hi = min_max([4, 8, 1])
print(lo, hi)

# Set: no duplicates, no order. Very fast "is it in?" checks.
ids = {101, 102, 103, 101}
print(ids)                      # duplicate 101 is gone
ids.add(104)
ids.discard(999)                # no error if missing
print(102 in ids)

a = {"CAN", "LIN", "Ethernet"}
b = {"Ethernet", "FlexRay"}
print("union       ", a | b)
print("intersection", a & b)
print("difference  ", a - b)

print(sorted(set([3, 1, 3, 2, 1])))   # remove duplicates from a list
# EXERCISE: find the words that appear in both sentences "i like python" and "python likes me".
