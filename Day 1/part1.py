"""
Day 1, Part 1: Dusty Shed

The Elves need to find six types of things for the train, but the records that
say what each ID means have been lost. All they have is a list of the ID on
every container, one per line. The first three types (the gizmos, contraptions
and apparatuses) are the ones they have lots of, so the job is to find the three
IDs that appear most often and multiply them together.

In the puzzle's example list the three most common IDs are 76, 57 and 43, and
multiplying them gives 186276.

My approach:
  - Read every line into a list of ints called ids.
  - counts is a dictionary from each ID to how many times it appears. For every
    ID I use counts.get(i, 0) + 1, which starts a new ID at 1 and adds 1 each
    time it is seen again.
  - heapq.nlargest(3, counts, key=counts.get) goes through the IDs and returns
    the 3 with the biggest counts. That avoids sorting the whole dictionary
    when I only want the top three.
  - The answer is those three IDs multiplied together. Note it is the IDs that
    are multiplied, not their counts.

This script reads "Day 1/data.txt", so it needs to be run from the main
Advent of Code folder and not from inside the Day 1 folder.
"""
import heapq

with open("Day 1/data.txt") as f:
    ids = [int(line) for line in f]

counts = {}
for i in ids:
    counts[i] = counts.get(i, 0) + 1

top3 = heapq.nlargest(3, counts, key=counts.get)

result = top3[0] * top3[1] * top3[2]

print("Largest 3 multiplied:", result)
