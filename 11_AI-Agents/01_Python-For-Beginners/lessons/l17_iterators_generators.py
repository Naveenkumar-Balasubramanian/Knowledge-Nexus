"""Lesson 17 - iterators and generators: produce values one at a time (saves memory)."""
nums = [10, 20, 30]
it = iter(nums)            # a for-loop does this behind the scenes
print(next(it), next(it), next(it))


def countdown(n):
    """A generator: 'yield' hands out one value and pauses until the next is asked for."""
    while n > 0:
        yield n
        n -= 1


for x in countdown(3):
    print("countdown", x)


def read_frames():
    """Pretend stream of CAN frames: a generator can be endless."""
    frame_id = 0x100
    while True:
        yield {"id": hex(frame_id), "data": [frame_id % 256]}
        frame_id += 1


stream = read_frames()
for _ in range(3):
    print(next(stream))

# Generator expression: like a list comprehension with () - nothing stored in memory
total = sum(n * n for n in range(1_000_000))
print("sum of squares:", total)
# EXERCISE: write a generator even_numbers(limit) and print the first five values.
