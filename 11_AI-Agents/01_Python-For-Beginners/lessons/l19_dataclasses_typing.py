"""Lesson 19 - dataclasses, type hints and enums: clean data objects with less code."""
from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class Severity(Enum):
    LOW = 1
    MEDIUM = 2
    HIGH = 3


@dataclass                     # writes __init__, __repr__ and __eq__ for you
class Finding:
    title: str
    severity: Severity
    cve: Optional[str] = None                      # may be missing
    tags: list[str] = field(default_factory=list)  # each object gets its own list


f1 = Finding("Open JTAG", Severity.HIGH, tags=["debug"])
f2 = Finding("Weak PIN", Severity.MEDIUM, cve="CVE-0000-0000")
print(f1)
print(f2.severity.name, f2.severity.value)

findings = sorted([f1, f2], key=lambda f: f.severity.value, reverse=True)
print([f.title for f in findings])


@dataclass(frozen=True)        # frozen = cannot be changed after creation
class Point:
    x: float
    y: float


p = Point(1.0, 2.0)
try:
    p.x = 5
except Exception as e:
    print("frozen:", type(e).__name__)
# Type hints are checked by tools (VS Code / mypy), not by Python at run time.
# EXERCISE: make a dataclass Board(name, soc, ram_gb) and print a list of two boards sorted by RAM.
