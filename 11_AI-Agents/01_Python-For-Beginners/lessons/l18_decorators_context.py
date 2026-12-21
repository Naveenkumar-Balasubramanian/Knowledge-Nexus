"""Lesson 18 - decorators and context managers (two features you'll see in AI code).

Decorator: a function that wraps another function to add behaviour (timing, logging, caching).
   @timer
   def work(): ...      is the same as      work = timer(work)
"""
import functools
import time
from contextlib import contextmanager


def timer(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = func(*args, **kwargs)
        print(f"{func.__name__} took {(time.perf_counter() - start) * 1000:.2f} ms")
        return result
    return wrapper


@timer
def slow_sum(n):
    return sum(range(n))


print(slow_sum(1_000_000))


@functools.lru_cache(maxsize=None)            # built-in decorator: remembers results
def fib(n):
    return n if n < 2 else fib(n - 1) + fib(n - 2)


print("fib(80) =", fib(80))


@contextmanager
def section(title):
    """A context manager: code before 'yield' runs on enter, after it on exit."""
    print(f"--- {title} start")
    try:
        yield
    finally:
        print(f"--- {title} end")


with section("training"):
    print("   ...working...")
# EXERCISE: write a decorator @shout that turns a function's returned text into UPPER CASE.
