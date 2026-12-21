"""Lesson 07 - lists: ordered, changeable collections.

   index:   0       1        2        3
          ['ECU', 'HSM', 'CAN', 'JTAG']
   index:  -4      -3       -2       -1
"""
parts = ["ECU", "HSM", "CAN", "JTAG"]
print(parts[0], parts[-1], parts[1:3], len(parts))

parts.append("UART")          # add at the end
parts.insert(1, "MCU")        # add at position 1
parts.remove("CAN")           # remove by value
last = parts.pop()            # remove and return the last item
print(parts, "popped:", last)

parts[0] = "Gateway"          # change an item
print(parts)

nums = [5, 2, 9, 1, 7]
print(sorted(nums), sum(nums), min(nums), max(nums))
nums.sort(reverse=True)       # sorts in place
print(nums, 9 in nums, nums.index(9))

# Lists can hold anything, even other lists (a 2D grid)
grid = [[1, 2, 3], [4, 5, 6]]
print(grid[1][2])             # row 1, column 2 -> 6

# IMPORTANT: assignment copies the LABEL, not the list
a = [1, 2, 3]
b = a          # b points to the SAME list
c = a.copy()   # c is a new list
a.append(4)
print("a", a, "b", b, "c", c)
# EXERCISE: make a list of 5 temperatures, print the average and the ones above it.
