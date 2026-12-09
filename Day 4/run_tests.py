import random
import unittest

from itertools import product

from part1 import min_instructions


def min_instructions_brute(barcode):
    """Independent cross-check: try every instruction string over the six colours."""
    n = len(barcode)
    for p in range(1, n + 1):
        for instr in product("roygbv", repeat=p):
            printed = [instr[i % p] for i in range(n)]
            if all(b == '?' or b == c for b, c in zip(barcode, printed)):
                return p


def total(barcodes):
    return sum(min_instructions(b) for b in barcodes if b)

EXAMPLES = [
    ("rgbrgbrgbr", 3),
    ("?rv", 2),
    ("o??v???y", 5),
    ("??bg?v??", 4),
    ("??b?????", 1),
    ("???", 1),
]


class TestExamples(unittest.TestCase):
    def test_each_example(self):
        for barcode, expected in EXAMPLES:
            with self.subTest(barcode=barcode):
                self.assertEqual(min_instructions(barcode), expected)

    def test_example_total(self):
        self.assertEqual(total(b for b, _ in EXAMPLES), 16)


class TestEdgeCases(unittest.TestCase):
    def test_single_char(self):
        self.assertEqual(min_instructions("r"), 1)
        self.assertEqual(min_instructions("?"), 1)

    def test_all_same(self):
        self.assertEqual(min_instructions("gggggggg"), 1)

    def test_all_unknown_is_never_zero(self):
        self.assertEqual(min_instructions("????????"), 1)

    def test_no_repetition_possible(self):
        self.assertEqual(min_instructions("rgbyovr"[:6]), 6)

    def test_two_char_conflict(self):
        self.assertEqual(min_instructions("rb"), 2)

    def test_period_with_gaps(self):
        self.assertEqual(min_instructions("r?r?r?r?"), 1)  # all known are r
        self.assertEqual(min_instructions("r?b?r?b?"), 4)  # p=2 and p=3 conflict
        self.assertEqual(min_instructions("rb?rb?r?"), 3)

    def test_unknown_in_first_cycle_filled_by_later(self):
        # p=2: even positions {?,?,g}, odd positions {b,b,?} -> consistent
        self.assertEqual(min_instructions("?b?bg?"), 2)

    def test_empty_lines_ignored_in_total(self):
        self.assertEqual(total(["r", "", "rb"]), 3)


class TestAgainstBruteForce(unittest.TestCase):
    def test_random_matches_brute_force(self):
        rng = random.Random(2026)
        for _ in range(400):
            n = rng.randint(1, 6)
            s = "".join(rng.choice("roygbv???") for _ in range(n))
            with self.subTest(barcode=s):
                self.assertEqual(min_instructions(s), min_instructions_brute(s))


class TestPart2(unittest.TestCase):
    def test_giant_barcode_example(self):
        doc = "rro?? ?g ?g??? ??r????? ??g? ?? yy?v?o ???v b?g?? ?y??v?or ????r?o ?? ????? ?r??v?r"
        self.assertEqual(min_instructions("".join(doc.split())), 16)


if __name__ == "__main__":
    unittest.main(verbosity=2)
