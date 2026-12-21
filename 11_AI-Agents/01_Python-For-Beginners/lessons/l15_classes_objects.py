"""Lesson 15 - classes and objects (object-oriented programming).

   class = blueprint            object = a thing built from the blueprint
   ┌───────────────┐            car1: brand="Tata",  speed=0
   │ class Car      │  ───────►  car2: brand="Mahindra", speed=40
   │  brand, speed  │
   │  accelerate()  │
   └───────────────┘
"""


class Car:
    wheels = 4                                # class attribute: shared by all cars

    def __init__(self, brand, speed=0):       # runs when you create a Car
        self.brand = brand                    # instance attributes: each car has its own
        self.speed = speed

    def accelerate(self, amount):             # method: a function that belongs to the object
        self.speed += amount
        return self.speed

    def __str__(self):                        # how print() shows the object
        return f"{self.brand} at {self.speed} km/h"


car1 = Car("Tata")
car2 = Car("Mahindra", speed=40)
car1.accelerate(30)
print(car1, "|", car2, "|", Car.wheels)


class BankAccount:
    def __init__(self, owner):
        self.owner = owner
        self._balance = 0                     # _ means "internal, please don't touch"

    @property                                 # read like an attribute, computed by a method
    def balance(self):
        return self._balance

    def deposit(self, amount):
        if amount <= 0:
            raise ValueError("deposit must be positive")
        self._balance += amount


acc = BankAccount("Naveen")
acc.deposit(500)
print(acc.owner, acc.balance)
# EXERCISE: make a class Sensor(name, value) with a method is_high(limit) -> bool.
