"""Lesson 16 - inheritance, polymorphism and special (dunder) methods.

            ECU (parent)
           /           \\
   BrakeECU             EngineECU     (children reuse and change the parent)
"""


class ECU:
    def __init__(self, name):
        self.name = name

    def diagnose(self):
        return f"{self.name}: OK"


class BrakeECU(ECU):
    def diagnose(self):                       # override: same name, new behaviour
        return f"{self.name}: brake pressure normal"


class EngineECU(ECU):
    def __init__(self, name, rpm):
        super().__init__(name)                # call the parent's __init__
        self.rpm = rpm

    def diagnose(self):
        base = super().diagnose()
        return f"{base}, rpm={self.rpm}"


# Polymorphism: same call, different behaviour per object
for ecu in [ECU("Gateway"), BrakeECU("ABS"), EngineECU("ECM", 900)]:
    print(ecu.diagnose(), "| is an ECU:", isinstance(ecu, ECU))


class Vector:
    def __init__(self, x, y):
        self.x, self.y = x, y

    def __add__(self, other):                 # makes  v1 + v2  work
        return Vector(self.x + other.x, self.y + other.y)

    def __eq__(self, other):                  # makes  v1 == v2  work
        return (self.x, self.y) == (other.x, other.y)

    def __repr__(self):                       # developer view of the object
        return f"Vector({self.x}, {self.y})"

    def __len__(self):
        return 2


v = Vector(1, 2) + Vector(3, 4)
print(v, v == Vector(4, 6), len(v))
# EXERCISE: add a class DoorECU(ECU) whose diagnose() reports "doors locked".
