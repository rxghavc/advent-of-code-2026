import random
import time
import unittest

import part1
import part2

EXAMPLE_SMALL = """
...#..
......
F...F.
L..7..
......
...#..
""".split()

EXAMPLE_SMALL_REPAIRED_PART_1 = """
F-7#F7
L.....
F..JF.
L..7..
F.....
L-J#LJ
""".split()

EXAMPLE_SMALL_LOOP = """
F-7#F7
L7|FJ|
FJLJFJ
L7F7L7
FJ|L7|
L-J#LJ
""".split()

EXAMPLE_RING = ["F-7", "|#|", "L-J"]

EXAMPLE_LARGE = """
..........
.|.F..|...
..|....-..
...L.F-..J
L...#...-.
.....-...|
..7#L..|..
|.........
..||..-.-.
..........
""".split()

EXAMPLE_LARGE_REPAIRED_PART_1 = """
F7F-.....7
|||F..|L..
..||FJL-..
...LJF-..J
L..7#L..-7
F..JF-.F7|
|F7#L..|||
|||F...JLJ
||||..---7
LJLJL----J
""".split()

EXAMPLE_LARGE_LOOP = """
F7F-7F7F-7
|||FJ||L7|
||||FJL-J|
|LJLJF---J
L--7#L---7
F--JF-7F7|
|F7#L7||||
|||F7|LJLJ
|||||L---7
LJLJL----J
""".split()

COSTS = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}
DIRECTIONS = {"|": "UD", "-": "LR", "F": "DR", "7": "DL", "L": "UR", "J": "UL"}
SHAPE_OF = {"DU": "|", "LR": "-", "DR": "F", "DL": "7", "RU": "L", "LU": "J"}
STEP = {"U": (-1, 0), "D": (1, 0), "L": (0, -1), "R": (0, 1)}
BACK = {"U": "D", "D": "U", "L": "R", "R": "L"}


def board_cost(board):
    """Print time of a board that is already fully known, worked out from the puzzle's rules."""
    return sum(
        COSTS[tile] * (1 + row + 1000 * col)
        for row, line in enumerate(board)
        for col, tile in enumerate(line)
        if tile in COSTS
    )


def two_row_ring(width):
    """The only single loop on a 2-row board: one ring round the edge."""
    return ["F" + "-" * (width - 2) + "7", "L" + "-" * (width - 2) + "J"]


def random_loop(rows, cols, rng):
    """
    A random board with a known single loop through every tile. Each 2x2 block
    starts as its own little ring, then a random spanning tree over the blocks
    decides which neighbouring rings get merged into one big loop. rows and cols
    are the number of blocks, so the board is 2*rows by 2*cols.
    """
    links = set()
    for i in range(rows):
        for j in range(cols):
            r, c = 2 * i, 2 * j
            for a, b in [((r, c), (r, c + 1)), ((r, c + 1), (r + 1, c + 1)),
                         ((r + 1, c + 1), (r + 1, c)), ((r + 1, c), (r, c))]:
                links.add(frozenset((a, b)))

    parent = {(i, j): (i, j) for i in range(rows) for j in range(cols)}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    pairs = [((i, j), (i, j + 1)) for i in range(rows) for j in range(cols - 1)]
    pairs += [((i, j), (i + 1, j)) for i in range(rows - 1) for j in range(cols)]
    rng.shuffle(pairs)
    for (i1, j1), (i2, j2) in pairs:
        if find((i1, j1)) == find((i2, j2)):
            continue
        parent[find((i1, j1))] = find((i2, j2))
        if i1 == i2:
            r, c = 2 * i1, 2 * j1 + 1
            links -= {frozenset(((r, c), (r + 1, c))), frozenset(((r, c + 1), (r + 1, c + 1)))}
            links |= {frozenset(((r, c), (r, c + 1))), frozenset(((r + 1, c), (r + 1, c + 1)))}
        else:
            r, c = 2 * i1 + 1, 2 * j1
            links -= {frozenset(((r, c), (r, c + 1))), frozenset(((r + 1, c), (r + 1, c + 1)))}
            links |= {frozenset(((r, c), (r + 1, c))), frozenset(((r, c + 1), (r + 1, c + 1)))}

    board = []
    for r in range(2 * rows):
        line = ""
        for c in range(2 * cols):
            directions = set()
            for link in links:
                if (r, c) in link:
                    (other,) = link - {(r, c)}
                    directions.add({v: k for k, v in STEP.items()}[(other[0] - r, other[1] - c)])
            line += SHAPE_OF["".join(sorted(directions))]
        board.append(line)
    return board


def blank_out(board, count, rng):
    """Replace `count` random tiles with damaged traces."""
    spots = rng.sample([(r, c) for r in range(len(board)) for c in range(len(board[0]))], count)
    result = [list(line) for line in board]
    for r, c in spots:
        result[r][c] = "."
    return ["".join(line) for line in result]


class TestRandomLoopHelper(unittest.TestCase):
    def test_every_tile_connects_to_two_matching_neighbours(self):
        rng = random.Random(1)
        for _ in range(20):
            board = random_loop(rng.randrange(1, 5), rng.randrange(1, 5), rng)
            for r, line in enumerate(board):
                for c, tile in enumerate(line):
                    for d in DIRECTIONS[tile]:
                        dr, dc = STEP[d]
                        self.assertTrue(0 <= r + dr < len(board) and 0 <= c + dc < len(line))
                        self.assertIn(BACK[d], DIRECTIONS[board[r + dr][c + dc]])

    def test_it_is_one_single_loop(self):
        rng = random.Random(2)
        for _ in range(20):
            board = random_loop(rng.randrange(1, 5), rng.randrange(1, 5), rng)
            start, previous, here, length = (0, 0), None, (0, 0), 0
            while True:
                length += 1
                options = [(here[0] + STEP[d][0], here[1] + STEP[d][1]) for d in DIRECTIONS[board[here[0]][here[1]]]]
                here, previous = [p for p in options if p != previous][0], here
                if here == start:
                    break
            self.assertEqual(length, len(board) * len(board[0]))


class TestPart1(unittest.TestCase):
    def test_small_example(self):
        self.assertEqual(part1.totalPrintTime(EXAMPLE_SMALL), 290521)

    def test_ring_example(self):
        self.assertEqual(part1.totalPrintTime(EXAMPLE_RING), 50104)

    def test_large_example(self):
        self.assertEqual(part1.totalPrintTime(EXAMPLE_LARGE), 1853455)

    def test_small_example_already_deduced(self):
        self.assertEqual(part1.totalPrintTime(EXAMPLE_SMALL_REPAIRED_PART_1), 290521)

    def test_large_example_already_deduced(self):
        self.assertEqual(part1.totalPrintTime(EXAMPLE_LARGE_REPAIRED_PART_1), 1853455)

    def test_deducing_is_stable(self):
        for board in (EXAMPLE_SMALL_REPAIRED_PART_1, EXAMPLE_LARGE_REPAIRED_PART_1):
            self.assertEqual(part1.totalPrintTime(board), board_cost(board))

    def test_position_factor_uses_row_and_column(self):
        expected = 5 * 1 + 7 * 1001 + 11 * 2 + 13 * 1002
        self.assertEqual(part1.totalPrintTime(["F7", "LJ"]), expected)

    def test_four_corners_are_forced(self):
        self.assertEqual(part1.totalPrintTime(["..", ".."]), part1.totalPrintTime(["F7", "LJ"]))

    def test_ring_with_damaged_sides(self):
        self.assertEqual(part1.totalPrintTime([".-.", ".#.", ".-."]), 50104)

    def test_obstructions_cost_nothing(self):
        self.assertEqual(part1.totalPrintTime(["#"]), 0)

    def test_nothing_can_be_deduced_in_the_middle_of_nowhere(self):
        self.assertEqual(part1.totalPrintTime(["#.#", "...", "#.#"]), 0)

    def test_a_full_loop_scores_what_the_rules_say(self):
        self.assertEqual(part1.totalPrintTime(EXAMPLE_SMALL_LOOP), board_cost(EXAMPLE_SMALL_LOOP))
        self.assertEqual(part1.totalPrintTime(EXAMPLE_LARGE_LOOP), board_cost(EXAMPLE_LARGE_LOOP))

    def test_random_full_boards_score_what_the_rules_say(self):
        rng = random.Random(3)
        for _ in range(30):
            board = random_loop(rng.randrange(1, 6), rng.randrange(1, 6), rng)
            with self.subTest(board=board):
                self.assertEqual(part1.totalPrintTime(board), board_cost(board))

    def test_damage_never_adds_time(self):
        rng = random.Random(4)
        for _ in range(40):
            board = random_loop(rng.randrange(2, 6), rng.randrange(2, 6), rng)
            damaged = blank_out(board, rng.randrange(1, len(board) * len(board[0]) // 2), rng)
            with self.subTest(damaged=damaged):
                self.assertLessEqual(part1.totalPrintTime(damaged), board_cost(board))

    def test_more_damage_never_adds_time(self):
        rng = random.Random(5)
        for _ in range(30):
            board = random_loop(rng.randrange(2, 6), rng.randrange(2, 6), rng)
            a = blank_out(board, 3, rng)
            more = [list(line) for line in a]
            for r, c in rng.sample([(r, c) for r in range(len(a)) for c in range(len(a[0]))], 4):
                more[r][c] = "."
            more = ["".join(line) for line in more]
            with self.subTest(a=a, more=more):
                self.assertLessEqual(part1.totalPrintTime(more), part1.totalPrintTime(a))


class TestPart2(unittest.TestCase):
    def test_small_example(self):
        self.assertEqual(part2.totalPrintTime(EXAMPLE_SMALL), 662985)

    def test_large_example(self):
        self.assertEqual(part2.totalPrintTime(EXAMPLE_LARGE), 2663193)

    def test_small_example_from_part_1_deductions(self):
        self.assertEqual(part2.totalPrintTime(EXAMPLE_SMALL_REPAIRED_PART_1), 662985)

    def test_large_example_from_part_1_deductions(self):
        self.assertEqual(part2.totalPrintTime(EXAMPLE_LARGE_REPAIRED_PART_1), 2663193)

    def test_already_a_loop_is_left_alone(self):
        self.assertEqual(part2.totalPrintTime(EXAMPLE_SMALL_LOOP), 662985)
        self.assertEqual(part2.totalPrintTime(EXAMPLE_LARGE_LOOP), 2663193)

    def test_ring_with_an_obstruction(self):
        self.assertEqual(part2.totalPrintTime(EXAMPLE_RING), 50104)
        self.assertEqual(part2.totalPrintTime([".-.", ".#.", ".-."]), 50104)
        self.assertEqual(part2.totalPrintTime(["...", ".#.", "..."]), 50104)

    def test_two_by_two(self):
        self.assertEqual(part2.totalPrintTime(["..", ".."]), board_cost(["F7", "LJ"]))

    def test_two_row_boards_only_have_one_loop(self):
        for width in range(2, 9):
            board = two_row_ring(width)
            with self.subTest(width=width):
                self.assertEqual(part2.totalPrintTime(["." * width, "." * width]), board_cost(board))

    def test_loop_rule_decides_what_part_1_cannot(self):
        self.assertGreater(part2.totalPrintTime(EXAMPLE_SMALL), part1.totalPrintTime(EXAMPLE_SMALL))
        self.assertGreater(part2.totalPrintTime(EXAMPLE_LARGE), part1.totalPrintTime(EXAMPLE_LARGE))

    def test_every_tile_is_counted(self):
        self.assertEqual(part2.totalPrintTime(EXAMPLE_SMALL), board_cost(EXAMPLE_SMALL_LOOP))
        self.assertEqual(part2.totalPrintTime(EXAMPLE_LARGE), board_cost(EXAMPLE_LARGE_LOOP))


class TestPart1AndPart2Agree(unittest.TestCase):
    def test_random_full_boards(self):
        rng = random.Random(6)
        for _ in range(30):
            board = random_loop(rng.randrange(1, 6), rng.randrange(1, 6), rng)
            with self.subTest(board=board):
                self.assertEqual(part2.totalPrintTime(board), part1.totalPrintTime(board))
                self.assertEqual(part2.totalPrintTime(board), board_cost(board))

    def test_part_2_never_scores_less_than_part_1(self):
        rng = random.Random(7)
        for _ in range(40):
            board = random_loop(rng.randrange(2, 6), rng.randrange(2, 6), rng)
            damaged = blank_out(board, rng.randrange(1, len(board) * len(board[0]) // 2), rng)
            with self.subTest(damaged=damaged):
                self.assertGreaterEqual(part2.totalPrintTime(damaged), part1.totalPrintTime(damaged))

    def test_lightly_damaged_loops_are_repaired_exactly(self):
        rng = random.Random(8)
        for _ in range(40):
            board = random_loop(rng.randrange(3, 7), rng.randrange(3, 7), rng)
            damaged = blank_out(board, rng.randrange(1, 5), rng)
            with self.subTest(damaged=damaged):
                self.assertEqual(part2.totalPrintTime(damaged), board_cost(board))

    def test_bigger_boards_still_solve(self):
        rng = random.Random(9)
        board = random_loop(10, 10, rng)
        damaged = blank_out(board, 6, rng)
        self.assertEqual(part2.totalPrintTime(damaged), board_cost(board))


class TestRealInput(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open("data.txt") as f:
            cls.grid = [line.strip() for line in f if line.strip()]

    def test_part1_total(self):
        self.assertEqual(part1.totalPrintTime(self.grid), 8117765593)

    def test_part2_total(self):
        self.assertEqual(part2.totalPrintTime(self.grid), 8827908951)

    def test_part2_is_fast(self):
        began = time.time()
        part2.totalPrintTime(self.grid)
        self.assertLess(time.time() - began, 20)

    def test_part2_scores_at_least_part1(self):
        self.assertGreater(part2.totalPrintTime(self.grid), part1.totalPrintTime(self.grid))


if __name__ == "__main__":
    unittest.main(verbosity=2)
