"""
Day 5 tests: Rhythmic Factory.

Your solution (part1.py) needs to expose:

    reachable_sum(buttons, max_presses=3) -> int

where `buttons` is a list of button labels with the square brackets removed,
e.g. ["9", "*9", "/2", "1->9", "oct", "bksp"]. It returns the sum of every
distinct number reachable from 0 in at most `max_presses` presses.

If your function has a different name or takes different arguments, change the
import and the `solve` wrapper below, nothing else needs touching.
"""
import random
import re
import unittest

from part1 import reachable_sum
from part2 import reachable_sum_unlimited


def solve(buttons, max_presses=3):
    return reachable_sum(buttons, max_presses)


def parse_line(line):
    """'[oct] [*7] [4]' -> ['oct', '*7', '4']"""
    return re.findall(r"\[([^\]]+)\]", line)


# ---------------------------------------------------------------------------
# Independent reference: plain recursion over every press sequence (no BFS, no
# visited set), so it cannot share a bug with a BFS solution.
# ---------------------------------------------------------------------------
def press(value, button):
    if button == "oct":
        return int(oct(value)[2:])
    if button == "bksp":
        return int(str(value)[:-1] or "0")
    if button.startswith("*"):
        return value * int(button[1:])
    if button.startswith("/"):
        return value // int(button[1:])
    if "->" in button:
        a, b = button.split("->")
        return int(str(value).replace(a, b))
    return int(str(value) + button)  # [A]: appending to 0 gives "0A" -> A


def reference_sum(buttons, max_presses=3):
    found = set()

    def walk(value, left):
        found.add(value)
        if left:
            for b in buttons:
                walk(press(value, b), left - 1)

    walk(0, max_presses)
    return sum(found)


class TestPressRules(unittest.TestCase):
    """Sanity-check the reference itself against every worked example in the brief."""

    def test_append(self):
        self.assertEqual(press(0, "3"), 3)
        self.assertEqual(press(3, "3"), 33)

    def test_multiply(self):
        self.assertEqual(press(0, "*11"), 0)
        self.assertEqual(press(123, "*11"), 1353)

    def test_divide(self):
        self.assertEqual(press(118, "/7"), 16)
        self.assertEqual(press(16, "/7"), 2)

    def test_replace(self):
        self.assertEqual(press(101, "1->8"), 808)
        self.assertEqual(press(0, "0->8"), 8)

    def test_octal(self):
        self.assertEqual(press(123, "oct"), 173)
        self.assertEqual(press(173, "oct"), 255)

    def test_backspace(self):
        self.assertEqual(press(26, "bksp"), 2)
        self.assertEqual(press(2, "bksp"), 0)
        self.assertEqual(press(0, "bksp"), 0)


class TestPuzzleExample(unittest.TestCase):
    BUTTONS = parse_line("[9] [*9] [/2] [1->9] [oct] [bksp]")

    def test_example_sum(self):
        self.assertEqual(solve(self.BUTTONS), 4268)

    def test_reference_agrees_with_example(self):
        self.assertEqual(reference_sum(self.BUTTONS), 4268)

    def test_example_distinct_numbers_counted_once(self):
        # 21 distinct numbers listed in the brief; several have multiple routes.
        listed = [0, 1, 2, 4, 5, 8, 9, 11, 13, 36, 40, 49, 81, 89, 99,
                  119, 121, 143, 729, 819, 891, 999]
        self.assertEqual(sum(listed), 4268)


class TestHandComputed(unittest.TestCase):
    def test_zero_presses_is_just_zero(self):
        self.assertEqual(solve(["9", "*9"], 0), 0)

    def test_one_press(self):
        self.assertEqual(solve(["9", "*9"], 1), 9)  # {0, 9}

    def test_single_append_button(self):
        # 0, 5, 55, 555
        self.assertEqual(solve(["5"]), 615)

    def test_append_zero_to_zero_stays_zero(self):
        self.assertEqual(solve(["0"]), 0)

    def test_append_two_digits_then_zero(self):
        # {0, 5, 50, 55, 500, 505, 550, 555}
        self.assertEqual(solve(["5", "0"]), 2220)

    def test_buttons_that_cannot_leave_zero(self):
        for b in ["*2", "/2", "oct", "bksp", "1->9"]:
            with self.subTest(button=b):
                self.assertEqual(solve([b]), 0)

    def test_zero_replacement_creates_value(self):
        # 0->8 turns 0 into 8; 8->0 is a no-op on 0 so only [0->8] matters
        # 0, 8, then 8 (0->8 on 8 has no zeros) -> {0, 8}
        self.assertEqual(solve(["0->8"]), 8)

    def test_leading_zeros_collapse(self):
        # [1] then [1->0]: 1,11,111 all become 0. Reachable = {0,1,11,111}
        self.assertEqual(solve(["1", "1->0"]), 123)

    def test_at_most_not_exactly_three(self):
        # [2] gives 2, 22, 222: shorter sequences must be included.
        self.assertEqual(solve(["2"]), 2 + 22 + 222)

    def test_division_rounds_down(self):
        # 0 -> 7 -> 3 (7//2) -> 1 (3//2): {0, 7, 3, 1, 77, 38, 19, 777, ...}
        self.assertEqual(solve(["7", "/2"]), reference_sum(["7", "/2"]))
        self.assertIn(1, {press(press(7, "/2"), "/2")})

    def test_octal_chain(self):
        # 0 -> 9 -> 11 -> 13; plus [9] appends. Cross-check with reference.
        self.assertEqual(solve(["9", "oct"]), reference_sum(["9", "oct"]))

    def test_max_presses_grows_the_set(self):
        buttons = ["9", "*9"]
        sums = [solve(buttons, n) for n in range(5)]
        self.assertEqual(sums, sorted(sums))
        self.assertEqual(len(set(sums)), len(sums))

    def test_duplicate_buttons_do_not_double_count(self):
        self.assertEqual(solve(["5", "5", "5"]), 615)


class TestRealInput(unittest.TestCase):
    def test_data_file_parses(self):
        with open("data.txt") as f:
            buttons = parse_line(f.read())
        self.assertGreater(len(buttons), 0)

    def test_data_file_matches_reference(self):
        with open("data.txt") as f:
            buttons = parse_line(f.read())
        self.assertEqual(solve(buttons), reference_sum(buttons))


class TestAgainstReference(unittest.TestCase):
    def test_random_button_sets(self):
        rng = random.Random(2026)

        def random_button():
            kind = rng.choice(["app", "mul", "div", "rep", "oct", "bksp"])
            if kind == "app":
                return str(rng.randint(0, 99))
            if kind == "mul":
                return "*" + str(rng.randint(0, 20))
            if kind == "div":
                return "/" + str(rng.randint(1, 20))
            if kind == "rep":
                return f"{rng.randint(0, 9)}->{rng.randint(0, 9)}"
            return kind

        for _ in range(300):
            buttons = [random_button() for _ in range(rng.randint(1, 6))]
            with self.subTest(buttons=buttons):
                self.assertEqual(solve(buttons), reference_sum(buttons))


LIMIT = 10_000  # screen shows at most four digits


def reference_sum_unlimited(buttons):
    """Fixed-point closure: keep applying every button to every known value
    until nothing new appears. An overflowing press does nothing."""
    found = {0}
    changed = True
    while changed:
        changed = False
        for v in list(found):
            for b in buttons:
                n = press(v, b)
                if n < LIMIT and n not in found:
                    found.add(n)
                    changed = True
    return sum(found)


class TestPart2(unittest.TestCase):
    EXAMPLE = parse_line("[9] [*9] [/2] [1->9] [oct] [bksp]")

    def test_example_sum(self):
        self.assertEqual(reachable_sum_unlimited(self.EXAMPLE), 35332647)

    def test_reference_agrees_with_example(self):
        self.assertEqual(reference_sum_unlimited(self.EXAMPLE), 35332647)

    def test_overflow_press_does_nothing(self):
        # 4096 * 2 = 8192 is allowed, 8192 * 2 = 16384 is not.
        self.assertEqual(reachable_sum_unlimited(["4", "*2"]),
                         reference_sum_unlimited(["4", "*2"]))
        self.assertEqual(press(8192, "*2"), 16384)  # press itself is uncapped

    def test_append_stops_at_four_digits(self):
        # only 0, 7, 77, 777, 7777 fit on the screen
        self.assertEqual(reachable_sum_unlimited(["7"]), 7 + 77 + 777 + 7777)

    def test_values_never_reach_five_digits(self):
        self.assertEqual(reachable_sum_unlimited(["9", "*9"]),
                         reference_sum_unlimited(["9", "*9"]))

    def test_buttons_that_cannot_leave_zero(self):
        for b in ["*2", "/2", "oct", "bksp", "1->9"]:
            with self.subTest(button=b):
                self.assertEqual(reachable_sum_unlimited([b]), 0)

    def test_unlimited_includes_part1_numbers(self):
        self.assertGreaterEqual(reachable_sum_unlimited(self.EXAMPLE),
                                solve(self.EXAMPLE))

    def test_data_file_matches_reference(self):
        with open("data.txt") as f:
            buttons = parse_line(f.read())
        self.assertEqual(reachable_sum_unlimited(buttons),
                         reference_sum_unlimited(buttons))

    def test_random_button_sets(self):
        rng = random.Random(5)

        def random_button():
            kind = rng.choice(["app", "mul", "div", "rep", "oct", "bksp"])
            if kind == "app":
                return str(rng.randint(0, 99))
            if kind == "mul":
                return "*" + str(rng.randint(0, 20))
            if kind == "div":
                return "/" + str(rng.randint(1, 20))
            if kind == "rep":
                return f"{rng.randint(0, 9)}->{rng.randint(0, 9)}"
            return kind

        for _ in range(100):
            buttons = [random_button() for _ in range(rng.randint(1, 5))]
            with self.subTest(buttons=buttons):
                self.assertEqual(reachable_sum_unlimited(buttons),
                                 reference_sum_unlimited(buttons))


if __name__ == "__main__":
    unittest.main(verbosity=2)
