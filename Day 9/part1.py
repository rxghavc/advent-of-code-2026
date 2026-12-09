"""
Day 9, Part 1: Peaceful Parlor

The mainboard is a grid where every tile is either an obstruction (#) or a trace
that connects in exactly two directions: | - F 7 L J. Many traces are damaged
and show as ".", and the job is to work out which ones can only be a single
shape. Each deduced trace takes its base print time (| 2, - 3, F 5, 7 7, L 11,
J 13) multiplied by a position factor of 1 + row + 1000 * column, and the answer
is the total print time of every trace that is known or can be deduced.

In the puzzle's first example the total is 290521.

My approach:
  - Every damaged tile starts off as "could be any of the six shapes". I keep
    this in a dictionary called options, from a position to the set of shapes it
    could still be. Obstructions are not in the dictionary at all.
  - Each shape is stored as the directions it connects to, for example F is "DR"
    (down and right). MOVES says how to step in each direction and which
    direction the neighbour would have to connect back with.
  - A shape is impossible for a tile if:
      * it connects towards something that is off the grid, an obstruction, or
        a tile that can't connect back, or
      * it does not connect towards a tile that has to connect to it, because
        every shape that tile could still be points at this one.
  - I keep going round every tile removing impossible shapes until a whole pass
    removes nothing. One tile being settled often settles its neighbours, which
    is why it has to repeat.
  - Any tile left with exactly one shape is deduced. Tiles with more than one
    shape left are skipped, as the puzzle says.
"""

SHAPES = {'|': 'UD', '-': 'LR', 'F': 'DR', '7': 'DL', 'L': 'UR', 'J': 'UL'}
COSTS = {'|': 2, '-': 3, 'F': 5, '7': 7, 'L': 11, 'J': 13}
MOVES = {'U': (-1, 0, 'D'), 'D': (1, 0, 'U'), 'L': (0, -1, 'R'), 'R': (0, 1, 'L')}


def isPossible(shape, row, col, options):
    """
    Returns True if the shape could sit at (row, col) given what its four
    neighbours could still be.

    For each direction, neighbour is the set of shapes the tile next door could
    be, or None if it is off the grid or an obstruction.
      1. If the shape connects that way, the neighbour must exist and at least
         one of its shapes must connect back, otherwise it is impossible.
      2. If the shape doesn't connect that way, it is impossible only when the
         neighbour exists and every one of its shapes connects towards this
         tile, because then something is left dangling.
    """
    for direction, (rowStep, colStep, back) in MOVES.items():
        neighbour = options.get((row + rowStep, col + colStep))
        connectsBack = [back in SHAPES[s] for s in neighbour] if neighbour else []
        if direction in SHAPES[shape]:
            if not any(connectsBack):
                return False
        elif connectsBack and all(connectsBack):
            return False
    return True


def totalPrintTime(grid):
    """
    Removes impossible shapes until nothing changes, then adds up the print time
    of every tile that has exactly one shape left.

    options starts with the known shape for each trace and all six shapes for
    each ".". The while loop does full passes over every tile and sets changed to
    True whenever a tile loses a shape, so it stops when a pass changes nothing.

    The print time of a tile is its base cost times (1 + row + 1000 * col).
    """
    options = {}
    for row, line in enumerate(grid):
        for col, tile in enumerate(line):
            if tile == '.':
                options[(row, col)] = set(SHAPES)
            elif tile != '#':
                options[(row, col)] = {tile}

    changed = True
    while changed:
        changed = False
        for (row, col), shapes in options.items():
            remaining = {s for s in shapes if isPossible(s, row, col, options)}
            if remaining != shapes:
                options[(row, col)] = remaining
                changed = True

    total = 0
    for (row, col), shapes in options.items():
        if len(shapes) == 1:
            total += COSTS[next(iter(shapes))] * (1 + row + 1000 * col)
    return total


if __name__ == '__main__':
    with open('data.txt') as f:
        grid = [line.strip() for line in f.readlines() if line.strip()]
    print(f"Total print time: {totalPrintTime(grid)}")
