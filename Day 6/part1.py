"""
Day 6, Part 1: Obscured Airfield

The lights form a square grid, but the instruction manual only lists which
lights are wired together, with the IDs scrambled. The job is to work out which
light sits exactly in the middle of the grid.

My approach:
  - Read the manual into an adjacency list. Connections aren't directional, so
    "7-8" adds 8 to 7's neighbours and 7 to 8's neighbours. Lights are taken
    from both sides of every line, so a light that only ever appears as someone
    else's neighbour is still counted.
  - In a square grid the lights have a fixed number of neighbours: corners have
    2, edge lights have 3 and inner lights have 4. So the four corners are just
    the lights with exactly 2 connections.
  - Do a BFS from each corner to get the number of wire steps from that corner
    to every light. In an n x n grid, the light at row r, column c is
    max(r, n-1-r) + max(c, n-1-c) steps from its furthest corner.
  - That value is smallest at the centre, where it is exactly n-1, and bigger
    everywhere else. So the middle light is the one whose furthest corner is
    closest. That needs only four BFS runs, however big the grid is.
  - A 1x1 grid has no wires, so its only light is the middle one.
"""
from collections import deque


def parse_manual(text):
    """
    Turns the manual text into an adjacency list: a dictionary where each light
    ID maps to the set of lights it is wired to.

    Each line looks like "7-8,12,40", meaning light 7 is wired to 8, 12 and 40.
    For each non-empty line:
      1. str.partition('-') splits it into the light on the left and the
         comma-separated list on the right.
      2. The left light is added to the graph with setdefault, so it exists
         even if it has no neighbours yet.
      3. Each light in the list is added the same way, then the wire is
         recorded in both directions. A wire has no direction, so "7-8" means
         7 knows about 8 and 8 knows about 7.

    Adding lights from both sides of every line means a light that only ever
    appears on the right of a line still gets its own entry. Using sets means a
    wire that is listed twice is only stored once.
    """
    graph = {}
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        light, _, rest = line.partition('-')
        graph.setdefault(light, set())
        for other in rest.split(','):
            other = other.strip()
            if other:
                graph.setdefault(other, set())
                graph[light].add(other)
                graph[other].add(light)
    return graph


def distances_from(graph, start):
    """
    A plain BFS that returns how many wire steps it takes to get from "start"
    to every light it can reach, as a dictionary {light: steps}.

    dist starts as {start: 0} and the queue holds just the start light. Until
    the queue is empty, take the light at the front and look at each of its
    neighbours. Any neighbour not in dist yet gets a distance one more than the
    current light's, and joins the back of the queue.

    BFS visits lights in order of distance, so the first time a light is seen
    is always by its shortest route, which is why it is never updated after
    that. dist doubles as the visited set, so no light is queued twice. In a
    connected grid every light ends up with an entry.
    """
    dist = {start: 0}
    queue = deque([start])
    while queue:
        light = queue.popleft()
        for neighbour in graph[light]:
            if neighbour not in dist:
                dist[neighbour] = dist[light] + 1
                queue.append(neighbour)
    return dist


def middle_light(graph):
    """
    Finds the ID of the light in the exact middle of the grid, using the corner
    idea from the approach above.

    A 1x1 grid has one light and no wires, so there are no corners to find and
    the only light is returned straight away.

    Otherwise:
      1. The corners are the lights with exactly 2 connections, since edge
         lights have 3 and inner lights have 4.
      2. A BFS from each corner gives all_dists, a list of four distance
         dictionaries, one per corner.
      3. For each light, take the largest of its four corner distances (how
         far it is from its furthest corner). min() then picks the light where
         that number is smallest.

    That works because the furthest-corner distance is smallest at the centre,
    where it is exactly n-1, and larger everywhere else. Only four BFS runs are
    needed however big the grid is, instead of one per light.
    """
    if len(graph) == 1:
        return next(iter(graph))

    corners = [light for light, links in graph.items() if len(links) == 2]
    all_dists = [distances_from(graph, corner) for corner in corners]

    return min(graph, key=lambda light: max(d[light] for d in all_dists))


if __name__ == "__main__":
    with open('data.txt') as file:
        text = file.read()
    if not text.strip():
        print("data.txt is empty, paste your puzzle input into it first.")
    else:
        print("ID of the middle light:", middle_light(parse_manual(text)))
