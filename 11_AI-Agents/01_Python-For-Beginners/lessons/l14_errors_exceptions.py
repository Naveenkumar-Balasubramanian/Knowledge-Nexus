"""Lesson 14 - errors and exceptions: try / except / else / finally.

   try ──ok──► else ──► finally
    │
    └─error──► except ──► finally
"""


def safe_divide(a, b):
    try:
        result = a / b
    except ZeroDivisionError:
        print("  cannot divide by zero")
        return None
    except TypeError as e:
        print("  wrong type:", e)
        return None
    else:
        return result            # only if no error
    finally:
        print("  (finally always runs)")


print(safe_divide(10, 2))
print(safe_divide(1, 0))
print(safe_divide("a", 2))


# Raise your own errors to stop bad input early
def set_speed(kmh):
    if kmh < 0:
        raise ValueError(f"speed must be >= 0, got {kmh}")
    return kmh


try:
    set_speed(-5)
except ValueError as e:
    print("Error:", e)


# Your own exception type
class SensorError(Exception):
    pass


try:
    raise SensorError("temperature sensor not responding")
except SensorError as e:
    print("Caught:", e)

# Common errors: NameError (unknown name), IndexError (list too short),
# KeyError (missing dict key), ValueError (bad value), TypeError (wrong type),
# FileNotFoundError, ImportError. Read the LAST line of the traceback first.
# EXERCISE: ask for a number with a default and print "not a number" if int() fails.
