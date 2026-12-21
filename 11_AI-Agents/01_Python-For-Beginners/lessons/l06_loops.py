"""Lesson 06 - loops: for and while."""
# for: repeat for each item
for fruit in ["apple", "banana", "mango"]:
    print("I like", fruit)

# range(start, stop, step) - stop is NOT included
for i in range(1, 6):
    print(i, end=" ")
print()
for i in range(10, 0, -3):
    print(i, end=" ")
print()

# enumerate gives index + item; zip walks two lists together
for i, fruit in enumerate(["apple", "banana"], start=1):
    print(i, fruit)
for name, score in zip(["Asha", "Ravi"], [91, 78]):
    print(name, score)

# while: repeat while a condition is True
n = 1
while n < 100:
    n *= 2
print("First power of 2 >= 100:", n)

# break stops the loop; continue skips to the next round
for i in range(10):
    if i == 3:
        continue
    if i == 6:
        break
    print("i =", i)

# else on a loop runs if it did NOT break
for d in range(2, 7):
    if 7 % d == 0:
        print("7 is not prime")
        break
else:
    print("7 is prime")

# Nested loops: a small multiplication table
for row in range(1, 4):
    print(" ".join(f"{row * col:3d}" for col in range(1, 6)))
# EXERCISE: print all even numbers from 2 to 20, then the sum of 1..100 with a loop.
