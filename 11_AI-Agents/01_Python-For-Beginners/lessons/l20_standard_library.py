"""Lesson 20 - a tour of the standard library (comes with Python, no pip needed)."""
import collections
import datetime as dt
import hashlib
import itertools
import os
import re
import statistics

# collections: Counter, defaultdict, deque, namedtuple
words = "can lin can eth can lin".split()
print(collections.Counter(words).most_common(2))
groups = collections.defaultdict(list)
for w in words:
    groups[w[0]].append(w)
print(dict(groups))
q = collections.deque([1, 2, 3])
q.appendleft(0)
q.pop()
print(q)

# datetime
now = dt.datetime(2026, 12, 21, 19, 45)
print(now.strftime("%d %b %Y %H:%M"), (now + dt.timedelta(days=10)).date())

# statistics
data = [3, 7, 7, 2, 9]
print(statistics.mean(data), statistics.median(data), statistics.stdev(data))

# itertools
print(list(itertools.combinations(["A", "B", "C"], 2)))
print(list(itertools.islice(itertools.count(100, 5), 4)))

# re: regular expressions (find patterns in text)
log = "ERR id=0x1A3 at 12:01, ERR id=0x2F0 at 12:05"
print(re.findall(r"id=(0x[0-9A-F]+)", log))

# hashlib: SHA-256 (you know this one from secure boot!)
print(hashlib.sha256(b"abc").hexdigest()[:16], "...")

# os: environment variables and paths
print(os.environ.get("HOME") or os.environ.get("USERPROFILE"))
# EXERCISE: count how many times each character appears in "secureboot" with Counter.
