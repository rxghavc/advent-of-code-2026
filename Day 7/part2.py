"""
Day 7, Part 2: Lava Flows (the X)

The barrel is buried under a giant X, and the X is a location in the same
instructions. The job is to find the coordinates of the location called X.

My approach:
  - Part 1's sweep can't do this. It only works forwards, from known locations
    to unknown ones, and X depends on locations that are never defined
    anywhere. For example X is between M and N, but M comes from P, and P is
    never given.
  - The answer is that each line is really an equation, and a set of equations
    can be solved together even when no single line gives a starting point.
    Using x coordinates as the example (y works the same way):
        "A is at 5,7"          ->  A = 5
        "A is +2,-3 from B"    ->  A - B = 2
        "A is between B and C" ->  2A - B - C = 0
    For instance X comes out as K minus 40, K is S minus 75, and other
    lines pin S down, so X is known even though no line states it.
  - The x and y coordinates never affect each other, so I solve the equations
    once for x and once for y.
  - To solve them I go through the equations one at a time, like simultaneous
    equations on paper. I swap in anything I've already solved, rearrange to get
    one name on its own, then tidy the earlier answers so they don't mention
    that name any more. At the end, a name is known when its answer has been
    reduced to just that name equal to a number.
  - I use Fraction instead of normal numbers, because the "between" lines
    divide by 2 and a float would slowly lose exactness. If the target ends up
    not fully pinned down, or two lines contradict each other, the code stops
    with an error instead of returning a wrong answer.

The same solver gives SHOVEL from Part 1 as a check (11063,10112).
"""
from fractions import Fraction

from part1 import parse_instruction


def to_equation(instruction, axis):
    """
    Turns one instruction into an equation for one axis (0 for x, 1 for y).
    The equation is returned as ({name: multiplier}, total), meaning the
    multipliers times their names add up to total.

      - "A is at 5,7"          -> ({A: 1}, 5)             for x
      - "A is +2,-3 from B"    -> ({A: 1, B: -1}, 2)      for x
      - "A is between B and C" -> ({A: 2, B: -1, C: -1}, 0)

    parse_instruction does the reading. For an "at" line the total is the
    coordinate on this axis. For an offset line it is the shift on this axis,
    because A minus B equals the shift. For a between line the total is 0,
    because A is the average of B and C, so 2A minus B minus C is zero.

    This assumes the line parsed properly, and the lines handed to it are
    always valid instructions.
    """
    name, kind, data = parse_instruction(instruction)
    if kind == 'at':
        return {name: 1}, data[axis]
    if kind == 'offset':
        base, dx, dy = data
        return {name: 1, base: -1}, (dx, dy)[axis]
    b, c = data
    return {name: 2, b: -1, c: -1}, 0


def solve(instructions, axis):
    """
    Solves all the equations for one axis together, like simultaneous
    equations. It returns {name: (terms, total)}, where terms is a dictionary
    of multipliers and total is the number it adds up to.

    solved holds the equations worked out so far, and each one is kept in a
    tidy form: the name it is "about" has a multiplier of 1, and none of the
    other names in it are themselves solved names. For each new equation:
      1. Convert the multipliers and total to Fractions, so nothing is ever
         rounded.
      2. Swap in any names that are already solved. If the equation mentions a
         solved name, subtract that name's equation enough times to cancel it
         out. After this the equation only mentions names that aren't solved.
      3. If nothing is left, the equation told us nothing new. Its total must
         be 0, otherwise two lines contradict each other, which is an error.
      4. Otherwise pick one name, and divide everything by its multiplier so
         that name has a multiplier of exactly 1. Now the equation says "this
         name equals (some other names) plus a total".
      5. Go back through the earlier answers, and wherever they mention this
         new name, swap it out with the same subtracting trick. That keeps the
         invariant above true for the next equation.
      6. Store the new equation in solved.

    A name is fully known when its equation contains only itself, meaning it
    reads "name = total". A name whose equation still mentions other names is
    only known relative to them, and isn't pinned down.
    """
    solved = {}
    for terms, total in (to_equation(i, axis) for i in instructions):
        terms = {n: Fraction(m) for n, m in terms.items()}
        total = Fraction(total)

        for name in [n for n in terms if n in solved]:
            multiplier = terms[name]
            known_terms, known_total = solved[name]
            for n, m in known_terms.items():
                terms[n] = terms.get(n, 0) - multiplier * m
            total -= multiplier * known_total
        terms = {n: m for n, m in terms.items() if m != 0}

        if not terms:
            assert total == 0, 'instructions contradict each other'
            continue

        name = next(iter(terms))
        divisor = terms[name]
        terms = {n: m / divisor for n, m in terms.items()}
        total /= divisor

        for other, (other_terms, other_total) in solved.items():
            if name in other_terms:
                multiplier = other_terms[name]
                for n, m in terms.items():
                    other_terms[n] = other_terms.get(n, 0) - multiplier * m
                other_total -= multiplier * total
                solved[other] = (
                    {n: m for n, m in other_terms.items() if m != 0},
                    other_total,
                )
        solved[name] = (terms, total)
    return solved


def find_location(instructions, target):
    """
    Returns the exact (x, y) of the named location, or raises an error if the
    instructions don't pin it down.

    It runs solve once for each axis. For the target, the equation has to have
    been reduced to just the target itself, so the check
    list(terms) == [target] is what says it is fully known. If the target still
    depends on other unknown names, the assertion fails with a message instead
    of giving back a made up number. Otherwise total is its coordinate on that
    axis, and the two axes are returned together as Fractions.
    """
    coords = []
    for axis in (0, 1):
        terms, total = solve(instructions, axis)[target]
        assert list(terms) == [target], f'{target} is not fully determined'
        coords.append(total)
    return tuple(coords)


if __name__ == '__main__':
    with open('data.txt') as f:
        instructions = [line.strip() for line in f if line.strip()]
    x, y = find_location(instructions, 'X')
    print(f'{x},{y}')
