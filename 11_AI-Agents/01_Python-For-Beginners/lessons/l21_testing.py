"""Lesson 21 - testing your code with assert and pytest.

Run the tests in this file with:   python -m pytest lessons/l21_testing.py -q
"""


def celsius_to_f(c: float) -> float:
    return c * 9 / 5 + 32


def is_valid_can_id(can_id: int) -> bool:
    """Standard CAN IDs are 11 bits: 0x000 to 0x7FF."""
    return 0 <= can_id <= 0x7FF


# pytest runs every function whose name starts with test_
def test_celsius_to_f():
    assert celsius_to_f(0) == 32
    assert celsius_to_f(100) == 212


def test_can_id_limits():
    assert is_valid_can_id(0x7FF)
    assert not is_valid_can_id(0x800)
    assert not is_valid_can_id(-1)


if __name__ == "__main__":
    # assert also works without pytest: it raises AssertionError if the condition is False
    test_celsius_to_f()
    test_can_id_limits()
    print("all checks passed")
# EXERCISE: write is_even(n) and a test_is_even() with three asserts.
