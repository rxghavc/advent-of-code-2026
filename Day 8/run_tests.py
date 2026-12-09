import random
import string
import time
import unittest

import part1
import part2

EXAMPLE_SEED = "abcde"

# The string the puzzle shows after step 11, to check against letter by letter.
EXAMPLE_STRING = "abcdeacbedccaedebcaecdebcaaccdebcdeaccdebbedeaccdeacbedeaccdceacbedeacc"


def make_seed(rng):
    """A random lowercase seed. Seeds under 3 letters can't run the algorithm."""
    return "".join(rng.choice(string.ascii_lowercase) for _ in range(rng.randrange(3, 12)))


class TestPart1(unittest.TestCase):
    def test_puzzle_example(self):
        self.assertEqual(part1.generatePassword(EXAMPLE_SEED, 60, 8), "dceacbed")

    def test_matches_the_puzzle_string(self):
        # every prefix of the puzzle's step-11 string, one letter at a time
        for i in range(1, len(EXAMPLE_STRING) + 1):
            with self.subTest(position=i):
                self.assertEqual(part1.generatePassword(EXAMPLE_SEED, i, 1), EXAMPLE_STRING[i - 1])

    def test_password_inside_the_seed(self):
        self.assertEqual(part1.generatePassword(EXAMPLE_SEED, 2, 3), "bcd")

    def test_password_crossing_the_end_of_the_seed(self):
        self.assertEqual(part1.generatePassword(EXAMPLE_SEED, 4, 5), "deacb")

    def test_whole_seed(self):
        self.assertEqual(part1.generatePassword(EXAMPLE_SEED, 1, 5), "abcde")

    def test_single_letter(self):
        self.assertEqual(part1.generatePassword(EXAMPLE_SEED, 1, 1), "a")

    def test_returns_exactly_the_requested_length(self):
        for length in [1, 2, 7, 30]:
            with self.subTest(length=length):
                self.assertEqual(len(part1.generatePassword(EXAMPLE_SEED, 100, length)), length)

    def test_only_uses_letters_from_the_seed(self):
        password = part1.generatePassword("grbnkwpq", 500, 50)
        self.assertTrue(set(password) <= set("grbnkwpq"))


class TestPart2(unittest.TestCase):
    def test_puzzle_example_with_the_offset(self):
        start = 60 + part2.OFFSET
        self.assertEqual(part2.generatePassword(EXAMPLE_SEED, start, 8), "edebcaac")

    def test_puzzle_example_without_the_offset(self):
        self.assertEqual(part2.generatePassword(EXAMPLE_SEED, 60, 8), "dceacbed")

    def test_offset_value(self):
        self.assertEqual(part2.OFFSET, 100000000000000)

    def test_matches_the_puzzle_string(self):
        for i in range(1, len(EXAMPLE_STRING) + 1):
            with self.subTest(position=i):
                self.assertEqual(part2.letterAt(EXAMPLE_SEED, i), EXAMPLE_STRING[i - 1])

    def test_letters_in_the_seed_are_read_directly(self):
        for i, letter in enumerate(EXAMPLE_SEED, start=1):
            self.assertEqual(part2.letterAt(EXAMPLE_SEED, i), letter)

    def test_first_letter_past_the_seed(self):
        # step 1 copies the 1st letter, so letter 6 is 'a'
        self.assertEqual(part2.letterAt(EXAMPLE_SEED, 6), "a")

    def test_every_step_boundary(self):
        # the first and last letter of each step's block are where an off-by-one would show
        brute = part1.generatePassword(EXAMPLE_SEED, 1, 400)
        for n in range(1, 25):
            first = len(EXAMPLE_SEED) + n * (n - 1) // 2 + 1
            last = len(EXAMPLE_SEED) + n * (n + 1) // 2
            for position in (first, last):
                with self.subTest(step=n, position=position):
                    self.assertEqual(part2.letterAt(EXAMPLE_SEED, position), brute[position - 1])

    def test_huge_position_only_uses_seed_letters(self):
        password = part2.generatePassword("grbnkwpq", 10 ** 18, 40)
        self.assertEqual(len(password), 40)
        self.assertTrue(set(password) <= set("grbnkwpq"))

    def test_huge_position_is_fast(self):
        began = time.time()
        part2.generatePassword("grbnkwpq", 10 ** 30, 100)
        self.assertLess(time.time() - began, 1)


class TestPart1AndPart2Agree(unittest.TestCase):
    def test_random_seeds_and_positions(self):
        rng = random.Random(2026)
        for _ in range(60):
            seed = make_seed(rng)
            start = rng.randrange(1, 5000)
            length = rng.randrange(1, 40)
            with self.subTest(seed=seed, start=start, length=length):
                self.assertEqual(
                    part2.generatePassword(seed, start, length),
                    part1.generatePassword(seed, start, length),
                )

    def test_every_position_up_to_a_few_thousand(self):
        for seed in ["abc", "grbnkwpq", "abcdefghijkl"]:
            brute = part1.generatePassword(seed, 1, 3000)
            for position in range(1, 3001):
                self.assertEqual(part2.letterAt(seed, position), brute[position - 1],
                                 f"seed {seed}, position {position}")

    def test_long_passwords_that_cross_many_steps(self):
        seed = "grbnkwpq"
        self.assertEqual(
            part2.generatePassword(seed, 1, 2000),
            part1.generatePassword(seed, 1, 2000),
        )


class TestRealInput(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open("data.txt") as f:
            lines = [line.strip() for line in f if line.strip()]
        cls.seed = lines[0].split(":")[1].strip()
        cls.start = int(lines[1].split(":")[1])
        cls.length = int(lines[2].split(":")[1])

    def test_part1_password(self):
        self.assertEqual(
            part1.generatePassword(self.seed, self.start, self.length),
            "krbknbpwkngqpwkr",
        )

    def test_part2_password(self):
        self.assertEqual(
            part2.generatePassword(self.seed, self.start + part2.OFFSET, self.length),
            "bgqkwkrbgqpwnkrb",
        )

    def test_part2_solver_agrees_on_part1(self):
        self.assertEqual(
            part2.generatePassword(self.seed, self.start, self.length),
            part1.generatePassword(self.seed, self.start, self.length),
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
