"""
Day 9, Part 2: Peaceful Parlor

Same mainboard as Part 1, but now every damaged trace has to be repaired so that
all the traces together form one single closed loop. The print time is worked
out the same way as before (base cost times 1 + row + 1000 * column), only now
every non-obstruction tile has a shape and counts towards the total.

In the puzzle's first example the total is 662985, and in the larger example it
is 2663193.

My approach:
  - Part 1's deduction isn't enough any more, because the loop rule can force
    things that look ambiguous tile by tile. So I think in terms of the links
    between neighbouring tiles instead of the shapes. Each link between two
    tiles is either unknown (0), used (1) or not used (-1), and every tile must
    end up with exactly two used links. Two used links out of four is exactly
    the six shapes, so this is the same puzzle.
  - Links are numbered from the tile they leave to the right or downwards:
    tile i has link 2i to its right neighbour and link 2i + 1 to the one below.
    ends says which two tiles a link joins and neighbours says which links touch
    each tile.
  - Two rules settle links (this is the Part 1 deduction again):
      * a tile with two used links must not use any of its unknown ones
      * a tile with only two links left that are not ruled out must use them both
    Settling a link can settle the tiles at each end of it, so I keep a queue of
    tiles to look at and carry on until it is empty.
  - To stop the loop closing too early I keep track of the pieces of path.
    For the two end tiles of a piece, other says where the far end is and size
    says how many tiles the piece has. Using a link that joins the two ends of
    the same piece closes a loop, which is only allowed if the piece has every
    tile on the board in it.
  - When the rules run out of things to settle I guess. I pick a tile that still
    has an unknown link, try that link as unused and as used, and propagate each
    guess. A guess that breaks a rule is thrown away. The states waiting to be
    tried are kept in a list called stack, and each one is a copy of the lists
    so a bad guess can simply be dropped.
  - A state with no tiles left to guess about is the finished loop. The input
    only has one possible loop, so the first one found is the answer.
"""
from collections import deque

COSTS = {'|': 2, '-': 3, 'F': 5, '7': 7, 'L': 11, 'J': 13}
SHAPES = {'DU': '|', 'LR': '-', 'DR': 'F', 'DL': '7', 'RU': 'L', 'LU': 'J'}
KNOWN = {'|': 'UD', '-': 'LR', 'F': 'DR', '7': 'DL', 'L': 'UR', 'J': 'UL'}


class BrokenRule(Exception):
    pass


def buildLinks(grid):
    """
    Works out which tiles exist and which links join them.

    A tile's number is row * width + column. neighbours[i] is a list of
    (other tile, link number, direction) for every non-obstruction tile next to
    tile i. A link going right from tile i is 2i and one going down is 2i + 1, so
    a link going left or up uses the number of the tile it comes from. ends[link]
    is the pair of tiles that link joins.
    """
    height, width = len(grid), len(grid[0])
    neighbours = {}
    ends = {}
    for row in range(height):
        for col in range(width):
            if grid[row][col] == '#':
                continue
            i = row * width + col
            neighbours[i] = []
            for direction, rowStep, colStep in (('R', 0, 1), ('D', 1, 0), ('L', 0, -1), ('U', -1, 0)):
                r, c = row + rowStep, col + colStep
                if 0 <= r < height and 0 <= c < width and grid[r][c] != '#':
                    j = r * width + c
                    if direction == 'R':
                        link = 2 * i
                    elif direction == 'D':
                        link = 2 * i + 1
                    elif direction == 'L':
                        link = 2 * j
                    else:
                        link = 2 * j + 1
                    neighbours[i].append((j, link, direction))
                    ends[link] = (min(i, j), max(i, j))
    return neighbours, ends


def useLink(state, ends, link, queue):
    """
    Marks a link as used. Raises BrokenRule if that isn't allowed.

    It isn't allowed if the link was already ruled out, if either tile would end
    up with more than two used links, or if it joins the two ends of the same
    piece of path before that piece contains every tile on the board.

    Otherwise the two pieces of path it joins are merged into one: the far ends
    of the two pieces now point at each other and both remember the new size.
    """
    links, used, free, other, size, total = state
    if links[link] == 1:
        return
    if links[link] == -1:
        raise BrokenRule
    a, b = ends[link]
    links[link] = 1
    used[a] += 1
    used[b] += 1
    if used[a] > 2 or used[b] > 2:
        raise BrokenRule
    if other[a] == b:
        if size[a] != total:
            raise BrokenRule
    else:
        farA, farB = other[a], other[b]
        other[farA], other[farB] = farB, farA
        size[farA] = size[farB] = size[a] + size[b]
    queue.append(a)
    queue.append(b)


def skipLink(state, ends, link, queue):
    """
    Marks a link as not used. Raises BrokenRule if it was already used or if a
    tile at either end would be left with fewer than two links to choose from.
    """
    links, used, free, other, size, total = state
    if links[link] == -1:
        return
    if links[link] == 1:
        raise BrokenRule
    a, b = ends[link]
    links[link] = -1
    free[a] -= 1
    free[b] -= 1
    if free[a] < 2 or free[b] < 2:
        raise BrokenRule
    queue.append(a)
    queue.append(b)


def settle(state, neighbours, ends, queue):
    """
    Keeps applying the two rules to the tiles in the queue until it is empty.

    free[i] is how many links tile i has that are not ruled out. If a tile
    already has two used links its unknown ones are skipped, and if it has only
    two links free they must both be used. Each change adds the tiles it touches
    back onto the queue so their neighbours get checked too.
    """
    links, used, free = state[0], state[1], state[2]
    while queue:
        i = queue.popleft()
        if used[i] == 2:
            for j, link, direction in neighbours[i]:
                if links[link] == 0:
                    skipLink(state, ends, link, queue)
        elif free[i] == 2:
            for j, link, direction in neighbours[i]:
                if links[link] == 0:
                    useLink(state, ends, link, queue)


def findLoop(grid):
    """
    Returns the finished state with every link decided, as described at the top.

    The starting state has one link per pair of neighbouring tiles, all unknown.
    Every known trace in the grid then uses the two links its shape points along
    and skips its other links, and settle spreads that as far as it will go.

    After that the loop takes a state off the stack and picks a tile that still
    has an unknown link, preferring one that already has a used link. If there
    isn't one, every tile has exactly two used links and that is the loop. If
    there is, it tries the link as skipped and as used on copies of the state,
    and a copy that settles without breaking a rule goes on the stack.
    """
    height, width = len(grid), len(grid[0])
    neighbours, ends = buildLinks(grid)
    free = [0] * (height * width)
    for i in neighbours:
        free[i] = len(neighbours[i])
    state = [[0] * (2 * height * width), [0] * (height * width), free,
             list(range(height * width)), [1] * (height * width), len(neighbours)]

    queue = deque(neighbours)
    for row in range(height):
        for col in range(width):
            if grid[row][col] in KNOWN:
                for j, link, direction in neighbours[row * width + col]:
                    if direction in KNOWN[grid[row][col]]:
                        useLink(state, ends, link, queue)
                    else:
                        skipLink(state, ends, link, queue)
    settle(state, neighbours, ends, queue)

    stack = [state]
    while stack:
        state = stack.pop()
        links, used, free = state[0], state[1], state[2]
        undecided = [i for i in neighbours if free[i] > 2 and used[i] < 2]
        if not undecided:
            return state
        i = min(undecided, key=lambda t: (free[t], -used[t]))
        link = next(link for j, link, direction in neighbours[i] if links[link] == 0)
        for guess in (skipLink, useLink):
            copy = [list(part) if isinstance(part, list) else part for part in state]
            queue = deque()
            try:
                guess(copy, ends, link, queue)
                settle(copy, neighbours, ends, queue)
            except BrokenRule:
                continue
            stack.append(copy)


def totalPrintTime(grid):
    """
    Adds up the print time of every tile in the finished loop.

    For each tile, the directions of its two used links are put in alphabetical
    order and joined into a string such as "DR", which SHAPES turns into the
    shape. The shape's base cost is multiplied by 1 + row + 1000 * col.
    """
    width = len(grid[0])
    neighbours, ends = buildLinks(grid)
    links = findLoop(grid)[0]
    total = 0
    for i, around in neighbours.items():
        directions = ''.join(sorted(d for j, link, d in around if links[link] == 1))
        total += COSTS[SHAPES[directions]] * (1 + i // width + 1000 * (i % width))
    return total


if __name__ == '__main__':
    with open('data.txt') as f:
        grid = [line.strip() for line in f.readlines() if line.strip()]
    print(f"Total print time of the repaired mainboard: {totalPrintTime(grid)}")
