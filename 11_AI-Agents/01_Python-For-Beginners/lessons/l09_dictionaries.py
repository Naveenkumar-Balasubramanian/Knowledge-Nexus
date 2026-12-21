"""Lesson 09 - dictionaries: key -> value lookup.

   key        value
   "name"  -> "Dragon Q6A"
   "soc"   -> "QCS6490"
   "ram"   -> 8
"""
board = {"name": "Dragon Q6A", "soc": "QCS6490", "ram": 8}
print(board["soc"])
print(board.get("gpu", "unknown"))     # .get avoids an error if the key is missing

board["ram"] = 16                      # change
board["storage"] = "NVMe"              # add
del board["name"]                      # delete
print(board)

for key, value in board.items():
    print(f"{key:8} = {value}")
print(list(board.keys()), list(board.values()), "soc" in board)

# Counting things with a dict
text = "the cat and the hat and the bat"
counts = {}
for word in text.split():
    counts[word] = counts.get(word, 0) + 1
print(counts)

# Nested data (this is what JSON looks like)
fleet = {
    "car1": {"model": "EV", "ecus": ["BMS", "VCU"]},
    "car2": {"model": "ICE", "ecus": ["ECM"]},
}
print(fleet["car1"]["ecus"][1])        # -> VCU
# EXERCISE: build a phone book dict of 3 people and print each name with their number.
