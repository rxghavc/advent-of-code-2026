"""
Day 3, Part 2: Foggy Forest (rotated squares)

Now the squares can be rotated, so they can sit at any angle as long as all
four corners are trees on the grid. Part 1 is just the special case where the
square is not tilted.

The problem with Part 1's approach is that "size" only lets me step straight
right and straight down. A tilted square needs a sideways step as well.

My approach:
  - Instead of one size, I describe a square by its first edge as a vector
    (a, b): from the starting tree, move a rows down and b columns right.
    When b is 0 the edge is straight down, which is exactly Part 1.
  - Rotating that edge by 90 degrees gives the vector (-b, a). So starting
    from p1 = (r, c), the four corners are:
        p2 = p1 + (a, b)
        p3 = p2 + (-b, a)  =  (r + a - b, c + b + a)
        p4 = p1 + (-b, a)  =  (r - b, c + a)
  - A square has four edges, which are four rotations of the same vector. If
    I only allow a >= 1 and b >= 0, exactly one of those four lands in that
    range, so every square is counted exactly once.

For each tree at (r, c), I:
  1. Skip it if it is ground (.).
  2. Loop a from 1 up to the largest value that fits in the grid.
  3. Loop b from 0 while a + b still fits across the columns. The columns
     used are c, c + b, c + b + a and c + a, so a + b has to stay below
     cols - c. b is limited by the width of the grid, NOT by a, because a
     steep tilt can have b bigger than a (and the exact 45 degree diamond has
     b equal to a).
  4. Work out p2, p3 and p4, and check that each one is inside the grid
     before looking at it. This matters now because r - b and r + a - b can
     go negative, and Python would not raise an error for a negative index,
     it would quietly read from the other end of the list.
  5. If all three corners are trees, add 1 to count.

The answer is count once every tree has been tried as the starting corner.
"""


def count_squares(file_path):
    """
    Reads the map from file_path and returns how many squares have a tree on
    all four corners, where the square is allowed to be tilted at any angle.

    The file is read into grid, a list of strings, so grid[r][c] is the cell at
    row r and column c. rows and cols are its height and width. Each tree is
    tried as the starting corner p1 = (r, c). Then, for each tree:
      1. Skip it if it is ground (.).
      2. Loop a from 1 up to the biggest value that fits, and b from 0 while
         a + b still fits across the columns. (a, b) is the first edge: a rows
         down and b columns right. b is limited by the width of the grid and not
         by a, because a steep tilt can have b bigger than a.
      3. Turn that edge by 90 degrees to get the rest of the square:
            p2 = (r + a, c + b)
            p3 = (r + a - b, c + b + a)
            p4 = (r - b, c + a)
      4. Check that each of p2, p3 and p4 is inside the grid before reading it,
         and that each is a tree. The inside check is needed because r - b and
         r + a - b can go negative, and Python would not raise an error for a
         negative index. It would quietly read from the other end of the list
         and give a wrong answer.
      5. If all three are trees, count goes up by 1.

    Restricting to a >= 1 and b >= 0 means exactly one of the four rotations of
    a square's edge is allowed, so each square is found from exactly one corner
    and is never counted twice. With b = 0 it finds the straight squares from
    Part 1, so Part 2's answer includes those too.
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
            
            for a in range(1, min(rows - r, cols - c)):
                for b in range(0, cols - c - a):
                    p2 = (r + a, c + b)
                    p3 = (r + a - b, c + b + a)
                    p4 = (r - b, c + a)
                    
                    if (0 <= p2[0] < rows and 0 <= p2[1] < cols and grid[p2[0]][p2[1]] == '#' and
                        0 <= p3[0] < rows and 0 <= p3[1] < cols and grid[p3[0]][p3[1]] == '#' and
                        0 <= p4[0] < rows and 0 <= p4[1] < cols and grid[p4[0]][p4[1]] == '#'):
                        count += 1
    return count

if __name__ == "__main__":
    file_path = 'data.txt'
    result = count_squares(file_path)
    print(result)