"""
Day 6, Part 2: Obscured Airfield (orientation)

The grid is untangled, but we don't know which way round it goes. Three lights
(IDs 1, 2 and 3) have required coordinates, and once the grid is flipped and
rotated to put them there, the job is to read off the coordinates of light 2026.

My approach:
  - Reuse Part 1's parser and BFS. First give every light *local* coordinates
    (x, y) inside the grid, with one corner as (0, 0). We don't know the real
    orientation yet, that comes later.
  - Pick a corner A. Its two neighbouring corners are the ones n-1 wire steps
    away (the opposite corner is 2(n-1) away). Call them B (along x) and C
    (along y). Then for any light, dA = x + y and dB = (n-1-x) + y, so
        x = (dA - dB + n - 1) / 2   and   y = dA - x.
    That is three BFS runs for the whole grid.
  - A flipped and rotated grid is one of the 8 symmetries of a square (4
    rotations, each with or without a mirror), plus a shift. For each of the 8
    I apply the symmetry to light 1, then shift so it lands on its required
    coordinates.
  - A candidate is only right if lights 2 and 3 then land exactly on their
    required coordinates too. Exactly one candidate should pass.
  - Apply that candidate to light 2026 and print its coordinates.

SYMMETRIES below is the list of those 8 symmetries. Each one swaps x and y or
not, and flips each axis or not.
"""
from part1 import parse_manual, distances_from

REQUIRED = {"1": (47, 30), "2": (29, 59), "3": (56, 35)}
TARGET = "2026"

SYMMETRIES = [
    lambda x, y: (x, y),
    lambda x, y: (-x, y),
    lambda x, y: (x, -y),
    lambda x, y: (-x, -y),
    lambda x, y: (y, x),
    lambda x, y: (-y, x),
    lambda x, y: (y, -x),
    lambda x, y: (-y, -x),
]


def local_coordinates(graph):
    """
    Gives every light an (x, y) position inside the grid, with one corner at
    (0, 0) and both coordinates running from 0 to n-1. The orientation is
    arbitrary at this point, it only has to be consistent.

    n is the side length, the square root of the number of lights. Then:
      1. Pick any corner (a light with 2 connections) as A, and run a BFS from
         it to get dist_a.
      2. Pick B as a corner exactly n-1 steps from A. Those are A's two
         neighbouring corners. The opposite corner is 2(n-1) away, so it can't
         be picked by mistake. Run a BFS from B to get dist_b.
      3. For a light at (x, y), dist_a = x + y and dist_b = (n-1-x) + y.
         Subtracting gives x = (dist_a - dist_b + n - 1) / 2, and then
         y = dist_a - x.

    Only two BFS runs happen here, however many lights there are. The //2 is
    safe because the top of that fraction is always even for a real grid.
    """
    n = round(len(graph) ** 0.5)
    corners = [light for light, links in graph.items() if len(links) == 2]

    a = corners[0]
    dist_a = distances_from(graph, a)
    b = next(k for k in corners if dist_a[k] == n - 1)
    dist_b = distances_from(graph, b)

    coords = {}
    for light in graph:
        x = (dist_a[light] - dist_b[light] + n - 1) // 2
        coords[light] = (x, dist_a[light] - x)
    return coords


def orient(graph, required):
    """
    Finds the one flip, rotation and shift that puts the required lights on
    their required coordinates, and returns {light: (x, y)} for the whole grid
    placed that way.

    It starts from the local coordinates, then takes the first required light
    as an anchor. For each of the 8 SYMMETRIES:
      1. Apply the symmetry to the anchor's local position. That is where it
         would land after flipping and rotating, before any shift.
      2. The shift (dx, dy) is whatever moves that spot onto the anchor's
         required coordinates.
      3. Apply the symmetry and the shift to every light to get a full
         candidate placement.
      4. Check the candidate against every required light, not just the
         anchor. Matching one light is guaranteed by how the shift was chosen,
         so the other two are what actually test the orientation.

    Candidates that pass are collected in matches. The puzzle only makes sense
    if exactly one passes, so anything else raises an error instead of quietly
    returning a guess.
    """
    local = local_coordinates(graph)
    anchor, (ax, ay) = next(iter(required.items()))

    matches = []
    for sym in SYMMETRIES:
        sx, sy = sym(*local[anchor])
        dx, dy = ax - sx, ay - sy
        placed = {}
        for light, pos in local.items():
            px, py = sym(*pos)
            placed[light] = (px + dx, py + dy)
        if all(placed[light] == pos for light, pos in required.items()):
            matches.append(placed)

    if len(matches) != 1:
        raise ValueError(f"expected exactly one valid orientation, found {len(matches)}")
    return matches[0]


def locate(text, required, target):
    """
    The whole of Part 2 in one call. It parses the manual with Part 1's
    parse_manual, orients the grid so the required lights land where they
    should, then returns the (x, y) of the target light.
    """
    return orient(parse_manual(text), required)[target]


if __name__ == "__main__":
    with open('data.txt') as file:
        text = file.read()
    x, y = locate(text, REQUIRED, TARGET)
    print(f"Coordinates of light {TARGET}: {x},{y}")
