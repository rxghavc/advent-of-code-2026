"""
Day 7, Part 1: Lava Flows

The input is a list of instructions that describe 2D locations by name. A
location is either given directly ("X is at 123,456"), given as a shift from
another location ("Y is -2,+8 from X"), or given as the halfway point between
two others ("Z is between X and Y"). Most of the lines are unrelated to the
shovel. The job is to find the coordinates of the location called SHOVEL.

My approach:
  - Every line is one of those three forms, so parse_instruction uses a regex
    for each and returns (name, kind, data). The regexes need the whole line to
    match, which means a line is never half-read as the wrong form.
  - The "is at" lines already give coordinates, so they go straight into a
    locations dictionary. The "offset" and "between" lines can't be worked out
    yet, so they wait in a pending list.
  - Then I keep sweeping through pending. On each pass, any line whose
    ingredients are all in locations gets worked out and added. An offset needs
    its one base location and a between needs both of its ends. Working one
    line out can unlock others that were stuck earlier, which is why the sweep
    repeats.
  - I stop as soon as SHOVEL is found. I also stop if a full pass works out
    nothing new, because then no more lines can ever be solved and the loop
    would spin forever.
  - The puzzle says a between is "exactly halfway", so the midpoint uses //2.
    That is safe for this input, and the answer is checked in Part 2 using
    exact fractions.

The input has many names that depend on locations that are never defined. They
just never get worked out, and they have no effect on SHOVEL.
"""
import re


def parse_instruction(instruction):
    """
    Reads one line of the input and returns (name, kind, data), where kind says
    which of the three forms it was and data holds the numbers or names that
    form needs:
      - "A is at 5,7"          -> ('A', 'at', (5, 7))
      - "A is +2,-3 from B"    -> ('A', 'offset', ('B', 2, -3))
      - "A is between B and C" -> ('A', 'between', ('B', 'C'))

    Each form has its own regex, tried in turn with re.fullmatch, so the whole
    line has to fit the pattern. The coordinates are turned into ints. The
    offset pattern needs an explicit + or - on each number, as the puzzle
    writes them, and int() reads the sign for us.

    A line that fits none of the forms returns (None, None, None), so the
    callers can skip it instead of crashing.
    """
    m = re.fullmatch(r'(\w+) is at (-?\d+),(-?\d+)', instruction)
    if m:
        return m[1], 'at', (int(m[2]), int(m[3]))

    m = re.fullmatch(r'(\w+) is ([+-]\d+),([+-]\d+) from (\w+)', instruction)
    if m:
        return m[1], 'offset', (m[4], int(m[2]), int(m[3]))

    m = re.fullmatch(r'(\w+) is between (\w+) and (\w+)', instruction)
    if m:
        return m[1], 'between', (m[2], m[3])

    return None, None, None


def calculate_midpoint(coords1, coords2):
    """
    Returns the point exactly halfway between two (x, y) points, by averaging
    the x values and the y values separately. It uses // so the result is
    always whole numbers.
    """
    return ((coords1[0] + coords2[0]) // 2, (coords1[1] + coords2[1]) // 2)


def calculate_offset(coords, offset):
    """
    Returns the point you reach by starting at (x, y) coords and moving by the
    offset (dx, dy). That is just adding the x parts and the y parts, and the
    offset can be negative to move left or up.
    """
    return (coords[0] + offset[0], coords[1] + offset[1])


def find_shovel_location(instructions):
    """
    Works through the instructions and returns the (x, y) of SHOVEL, or None
    if it can't be worked out from them.

    Setting up:
      1. Each line is parsed. An "at" line goes straight into locations, since
         it already gives coordinates. Every other recognised line goes into
         pending as (name, kind, data) to be worked out later. Lines that
         didn't parse are dropped.

    Then the sweep, repeated while SHOVEL is unknown and the last pass made
    progress:
      2. Go through pending. A name that is already in locations is skipped.
      3. A "between" line is worked out only when both of its end points are
         in locations, using calculate_midpoint.
      4. An "offset" line is worked out only when its base location is in
         locations, using calculate_offset.
      5. Every time a location is added, progress is set so there will be
         another pass, because that new location might be the missing piece
         for a line further back in the list.

    If a whole pass adds nothing, progress stays False and the loop ends. That
    is what stops it running forever when SHOVEL depends on something that is
    never defined. locations.get returns None in that case.
    """
    locations = {}
    pending = []

    for instruction in instructions:
        name, kind, data = parse_instruction(instruction)
        if kind == 'at':
            locations[name] = data
        elif kind is not None:
            pending.append((name, kind, data))

    progress = True
    while 'SHOVEL' not in locations and progress:
        progress = False
        for name, kind, data in pending:
            if name in locations:
                continue
            if kind == 'between':
                loc1, loc2 = data
                if loc1 in locations and loc2 in locations:
                    locations[name] = calculate_midpoint(locations[loc1], locations[loc2])
                    progress = True
            elif kind == 'offset':
                offset_name, offset_x, offset_y = data
                if offset_name in locations:
                    locations[name] = calculate_offset(locations[offset_name], (offset_x, offset_y))
                    progress = True

    return locations.get('SHOVEL')


if __name__ == '__main__':
    with open('data.txt') as f:
        instructions = [line.strip() for line in f if line.strip()]
    x, y = find_shovel_location(instructions)
    print(f'{x},{y}')
