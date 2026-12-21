"""Lesson 11 - comprehensions, lambda, map/filter/sorted: short ways to build data."""
nums = [1, 2, 3, 4, 5, 6]

# Long way
squares = []
for n in nums:
    squares.append(n * n)

# List comprehension: [expression for item in collection if condition]
squares = [n * n for n in nums]
evens = [n for n in nums if n % 2 == 0]
print(squares, evens)

# Dict and set comprehensions
square_map = {n: n * n for n in nums}
lengths = {len(w) for w in ["a", "bb", "cc", "ddd"]}
print(square_map, lengths)

# lambda: a tiny unnamed function
double = lambda x: x * 2          # noqa: E731  (fine for learning)
print(double(21))

print(list(map(lambda n: n * 10, nums)))
print(list(filter(lambda n: n > 3, nums)))

people = [("Asha", 31), ("Ravi", 25), ("Mei", 28)]
print(sorted(people, key=lambda p: p[1]))            # sort by age
print(max(people, key=lambda p: p[1])[0])            # oldest name

# any / all
print(any(n > 5 for n in nums), all(n > 0 for n in nums))
# EXERCISE: from words = ["ecu", "hsm", "can", "jtag"] make a list of the upper-case words longer than 3 letters.
