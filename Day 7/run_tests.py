import random
import unittest
from fractions import Fraction

from part1 import (
    calculate_midpoint,
    calculate_offset,
    find_shovel_location,
    parse_instruction,
)
from part2 import find_location, solve, to_equation

EXAMPLE = """A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B""".splitlines()

# X can only be found by solving the lines together: M needs P, and P is never
# given, but K is between R and P, and K is a shift from S, which is
# known. N cancels out, so X = K - (40, 40).
BACKWARDS = [
    "X is between M and N",
    "M is -40,-40 from P",
    "R is +40,+40 from N",
    "K is between R and P",
    "K is -75,-30 from S",
    "S is at 1000,2000",
]


def make_instructions(n, rng):
    """
    Build a random puzzle with a known answer. Returns (lines, truth), where
    truth maps every name to its real (x, y). Names depend on earlier names in
    a random mix of the three forms, then the lines are shuffled.
    """
    names = [f"N{i}" for i in range(n)]
    truth = {}
    lines = []
    for i, name in enumerate(names):
        if i < 3:
            # doubled so every midpoint below is a whole number
            truth[name] = (rng.randrange(0, 5000) * 2, rng.randrange(0, 5000) * 2)
            lines.append(f"{name} is at {truth[name][0]},{truth[name][1]}")
            continue
        kind = rng.choice(["offset", "between"])
        if kind == "offset":
            base = rng.choice(names[:i])
            dx, dy = rng.randrange(-300, 300), rng.randrange(-300, 300)
            truth[name] = (truth[base][0] + dx, truth[base][1] + dy)
            lines.append(f"{name} is {dx:+d},{dy:+d} from {base}")
        else:
            a, b = rng.sample(names[:i], 2)
            mx = truth[a][0] + truth[b][0]
            my = truth[a][1] + truth[b][1]
            if mx % 2 or my % 2:
                # the halfway point isn't whole, so fall back to an offset
                base = rng.choice(names[:i])
                dx, dy = rng.randrange(-300, 300), rng.randrange(-300, 300)
                truth[name] = (truth[base][0] + dx, truth[base][1] + dy)
                lines.append(f"{name} is {dx:+d},{dy:+d} from {base}")
            else:
                truth[name] = (mx // 2, my // 2)
                lines.append(f"{name} is between {a} and {b}")
    rng.shuffle(lines)
    return lines, truth


class TestParsing(unittest.TestCase):
    def test_at(self):
        self.assertEqual(parse_instruction("A is at 5,7"), ("A", "at", (5, 7)))

    def test_at_negative_coordinates(self):
        self.assertEqual(parse_instruction("A is at -5,-7"), ("A", "at", (-5, -7)))

    def test_offset(self):
        self.assertEqual(
            parse_instruction("A is +2,-3 from B"), ("A", "offset", ("B", 2, -3))
        )

    def test_offset_with_zeros(self):
        self.assertEqual(
            parse_instruction("G is +0,-0 from H"), ("G", "offset", ("H", 0, 0))
        )

    def test_between(self):
        self.assertEqual(
            parse_instruction("A is between B and C"), ("A", "between", ("B", "C"))
        )

    def test_unknown_line(self):
        self.assertEqual(parse_instruction("hello there"), (None, None, None))

    def test_line_is_not_half_read(self):
        # extra words on the end shouldn't be quietly ignored
        self.assertEqual(parse_instruction("A is at 5,7 oops"), (None, None, None))


class TestHelpers(unittest.TestCase):
    def test_midpoint(self):
        self.assertEqual(calculate_midpoint((123, 456), (121, 464)), (122, 460))

    def test_offset(self):
        self.assertEqual(calculate_offset((123, 456), (-2, 8)), (121, 464))


class TestPart1(unittest.TestCase):
    def test_puzzle_example(self):
        self.assertEqual(find_shovel_location(EXAMPLE), (10185, 13797))

    def test_line_order_does_not_matter(self):
        lines = EXAMPLE[:]
        random.Random(1).shuffle(lines)
        self.assertEqual(find_shovel_location(lines), (10185, 13797))

    def test_unrelated_lines_are_ignored(self):
        noise = ["Z1 is between Z2 and Z3", "Z4 is +1,+1 from Z5", "Z6 is at 1,1"]
        self.assertEqual(find_shovel_location(EXAMPLE + noise), (10185, 13797))

    def test_unsolvable_shovel_returns_none_instead_of_looping(self):
        self.assertIsNone(find_shovel_location(["SHOVEL is between A and B"]))

    def test_shovel_given_directly(self):
        self.assertEqual(find_shovel_location(["SHOVEL is at 3,4"]), (3, 4))

    def test_chain_needing_several_passes(self):
        # the lines are in the worst order: each one needs the one after it
        lines = [
            "SHOVEL is +1,+1 from D",
            "D is +1,+1 from C",
            "C is +1,+1 from B",
            "B is +1,+1 from A",
            "A is at 0,0",
        ]
        self.assertEqual(find_shovel_location(lines), (4, 4))


class TestEquations(unittest.TestCase):
    def test_at_equation(self):
        self.assertEqual(to_equation("A is at 5,7", 0), ({"A": 1}, 5))
        self.assertEqual(to_equation("A is at 5,7", 1), ({"A": 1}, 7))

    def test_offset_equation(self):
        self.assertEqual(to_equation("A is +2,-3 from B", 0), ({"A": 1, "B": -1}, 2))
        self.assertEqual(to_equation("A is +2,-3 from B", 1), ({"A": 1, "B": -1}, -3))

    def test_between_equation(self):
        self.assertEqual(
            to_equation("A is between B and C", 0), ({"A": 2, "B": -1, "C": -1}, 0)
        )


class TestPart2(unittest.TestCase):
    def test_puzzle_example_shovel(self):
        self.assertEqual(find_location(EXAMPLE, "SHOVEL"), (10185, 13797))

    def test_solves_backwards_where_part1_cannot(self):
        self.assertEqual(find_location(BACKWARDS, "X"), (885, 1930))
        # same lines with X renamed SHOVEL: Part 1's forward sweep gives up
        renamed = [line.replace("X ", "SHOVEL ", 1) if line.startswith("X ") else line
                   for line in BACKWARDS]
        self.assertIsNone(find_shovel_location(renamed))
        self.assertEqual(find_location(renamed, "SHOVEL"), (885, 1930))

    def test_answers_are_exact_fractions(self):
        lines = ["A is at 0,0", "B is at 1,1", "M is between A and B"]
        self.assertEqual(find_location(lines, "M"), (Fraction(1, 2), Fraction(1, 2)))

    def test_not_fully_determined_raises(self):
        # X is known relative to S, but S is never given
        lines = ["X is +5,+5 from S"]
        with self.assertRaises(AssertionError):
            find_location(lines, "X")

    def test_unknown_name_raises(self):
        with self.assertRaises(KeyError):
            find_location(["A is at 1,1"], "NOPE")

    def test_contradiction_raises(self):
        lines = ["A is at 1,1", "B is +1,+1 from A", "B is at 9,9"]
        with self.assertRaises(AssertionError):
            solve(lines, 0)

    def test_repeated_consistent_lines_are_fine(self):
        lines = ["A is at 1,1", "B is +1,+1 from A", "B is +1,+1 from A"]
        self.assertEqual(find_location(lines, "B"), (2, 2))

    def test_line_order_does_not_matter(self):
        lines = BACKWARDS[:]
        random.Random(5).shuffle(lines)
        self.assertEqual(find_location(lines, "X"), (885, 1930))

    def test_no_floats_creep_in(self):
        for axis in (0, 1):
            for terms, total in solve(BACKWARDS, axis).values():
                self.assertIsInstance(total, Fraction)
                for multiplier in terms.values():
                    self.assertIsInstance(multiplier, Fraction)


class TestGeneratedPuzzles(unittest.TestCase):
    def test_every_name_is_recovered(self):
        rng = random.Random(2026)
        for n in [5, 10, 40, 150]:
            for _ in range(5):
                lines, truth = make_instructions(n, rng)
                with self.subTest(n=n):
                    for name, point in truth.items():
                        self.assertEqual(find_location(lines, name), point)

    def test_part1_and_part2_agree(self):
        rng = random.Random(7)
        for _ in range(20):
            lines, truth = make_instructions(30, rng)
            target = rng.choice(sorted(truth))
            renamed =[" ".join("SHOVEL" if w == target else w for w in line.split())
                       for line in lines]
            with self.subTest(target=target):
                self.assertEqual(find_shovel_location(renamed), truth[target])
                self.assertEqual(find_location(renamed, "SHOVEL"), truth[target])


class TestRealInput(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open("data.txt") as f:
            cls.lines = [line.strip() for line in f if line.strip()]

    def test_part1_shovel(self):
        self.assertEqual(find_shovel_location(self.lines), (11063, 10112))

    def test_part2_solver_agrees_on_shovel(self):
        self.assertEqual(find_location(self.lines, "SHOVEL"), (11063, 10112))

    def test_part2_x(self):
        self.assertEqual(find_location(self.lines, "X"), (19168, 18757))

    def test_no_instructions_contradict_each_other(self):
        for axis in (0, 1):
            solve(self.lines, axis)


if __name__ == "__main__":
    unittest.main(verbosity=2)
