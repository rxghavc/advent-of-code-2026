"""
Day 1, Part 2: Dusty Shed

Same list of IDs as Part 1. The last three types (the thingamabobs, thingamajigs
and screws) are the ones the Elves have very few containers of, so this time the
job is to find the three IDs that appear least often and multiply them together.

In the puzzle's example list the three least common IDs are 45, 78 and 55, and
multiplying them gives 193050.

My approach:
  - It is exactly Part 1 with one word changed. I read the IDs into a list and
    count how often each one appears in the counts dictionary.
  - heapq.nsmallest(3, counts, key=counts.get) returns the 3 IDs with the
    smallest counts, in the same way nlargest returned the biggest.
  - The answer is those three IDs multiplied together, not their counts.

This script reads "Day 1/data.txt", so it needs to be run from the main
Advent of Code folder and not from inside the Day 1 folder.
"""
import heapq

with open("Day 1/data.txt") as f:
    ids = [int(line) for line in f]

counts = {}
for i in ids:
    counts[i] = counts.get(i, 0) + 1

top3 = heapq.nsmallest(3, counts, key=counts.get)

result = top3[0] * top3[1] * top3[2]

print("Smallest 3 multiplied:", result)
