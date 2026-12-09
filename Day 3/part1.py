"""
Day 3, Part 1: Foggy Forest

The map is a grid where # is a tree and . is ground. The job is to count how
many times four trees sit exactly on the four corners of a grid-aligned
square, meaning a square with straight, horizontal and vertical sides.

My approach:
  - grid is a list of strings, one per line, so grid[r][c] is the cell in row
    r and column c.
  - Every square has exactly one top-left corner, so I treat each tree as a
    possible top-left corner. That way every square is counted once and I
    never have to worry about counting it again from its other corners.
  - size is the gap between corners. A 2x2 block of trees is size 1, because
    its corners are one step apart.

For each cell, I:
  1. Skip it straight away if it is ground (.), since a corner must be a tree.
  2. Work out max_size, the biggest square that still fits inside the grid
     from here: min(rows - r, cols - c) - 1. Going any bigger would run off
     the bottom or the right edge.
  3. Try every size from 1 up to max_size.
  4. Check the other three corners: top-right grid[r][c + size], bottom-left
     grid[r + size][c], and bottom-right grid[r + size][c + size]. If all
     three are trees, that is one square, so I add 1 to count.

Because max_size already keeps every corner inside the grid, no extra bounds
checks are needed. The answer is count once every cell has been tried.

This was like valid sudoku Leetcode problem.
"""


def count_squares(file_path):
    """
    Reads the map from file_path and returns how many squares have a tree on
    all four corners, with the sides running straight along the rows and
    columns.

    The file is read into grid, a list of strings with the newline stripped off
    each one, so grid[r][c] is the cell at row r and column c. rows and cols
    are the grid's height and width.

    Every square has exactly one top-left corner, so each tree is tried as that
    corner and every square is counted once. For each cell:
      1. Skip it if it is ground (.), because a corner must be a tree.
      2. max_size is the biggest square that still fits from here:
         min(rows - r, cols - c) - 1. A bigger one would run off the bottom or
         right edge.
      3. For each size from 1 up to max_size, look at the other three corners:
         top-right grid[r][c + size], bottom-left grid[r + size][c] and
         bottom-right grid[r + size][c + size]. If all three are trees, that
         is one more square, so count goes up by 1.

    No bounds checks are needed on the corners because max_size already keeps
    every one of them inside the grid. size starts at 1, so a single tree on its
    own never counts as a square.
    """
    with open(file_path, 'r') as file:
        grid = [line.strip() for line in file.readlines()]

    rows = len(grid)
    cols = len(grid[0])
    count = 0

    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == '.':
                continue
            
            max_size = min(rows - r, cols - c) - 1
            for size in range(1, max_size + 1):
                if (grid[r][c + size] == '#' and
                    grid[r + size][c] == '#' and
                    grid[r + size][c + size] == '#'):
                    count += 1

    return count

file_path = 'data.txt'
result = count_squares(file_path)
print("The max amount of squares is:", result)