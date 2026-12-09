import random
import unittest
from collections import deque

from part1 import parse_manual, middle_light
from part2 import locate, orient, local_coordinates, REQUIRED, SYMMETRIES

EXAMPLE = """7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3"""


def solve(text):
    return middle_light(parse_manual(text))


def eccentricity_centre(graph):
    """Independent reference: BFS from every light, pick the smallest max distance."""
    def ecc(start):
        dist = {start: 0}
        q = deque([start])
        while q:
            x = q.popleft()
            for y in graph[x]:
                if y not in dist:
                    dist[y] = dist[x] + 1
                    q.append(y)
        return max(dist.values())

    return min(graph, key=ecc)


def make_manual(n, rng):
    """Build a random n x n grid with scrambled IDs; return (manual text, middle ID)."""
    ids = rng.sample(range(1, 10 * n * n), n * n)
    cell = lambda r, c: str(ids[r * n + c])
    edges = []
    for r in range(n):
        for c in range(n):
            if c + 1 < n:
                edges.append((cell(r, c), cell(r, c + 1)))
            if r + 1 < n:
                edges.append((cell(r, c), cell(r + 1, c)))
    lines = {}
    for a, b in edges:
        if rng.random() < 0.5:
            a, b = b, a
        lines.setdefault(a, []).append(b)
    rows = [f"{k}-{','.join(v)}" for k, v in lines.items()]
    rng.shuffle(rows)
    return "\n".join(rows), cell(n // 2, n // 2)


class TestParsing(unittest.TestCase):
    def test_connections_are_undirected(self):
        g = parse_manual("1-2")
        self.assertEqual(g, {"1": {"2"}, "2": {"1"}})

    def test_multiple_neighbours(self):
        g = parse_manual("5-7,6,2")
        self.assertEqual(g["5"], {"7", "6", "2"})
        self.assertEqual(g["6"], {"5"})

    def test_light_only_on_right_side_is_counted(self):
        self.assertEqual(set(parse_manual("1-2,3")), {"1", "2", "3"})

    def test_blank_lines_ignored(self):
        self.assertEqual(len(parse_manual("1-2\n\n3-2\n")), 3)

    def test_example_degrees(self):
        g = parse_manual(EXAMPLE)
        self.assertEqual(len(g), 9)
        degrees = sorted(len(v) for v in g.values())
        self.assertEqual(degrees, [2, 2, 2, 2, 3, 3, 3, 3, 4])


class TestExample(unittest.TestCase):
    def test_example_middle_is_6(self):
        self.assertEqual(solve(EXAMPLE), "6")

    def test_reference_agrees_with_example(self):
        self.assertEqual(eccentricity_centre(parse_manual(EXAMPLE)), "6")


class TestEdgeCases(unittest.TestCase):
    def test_single_light(self):
        g = {"42": set()}
        self.assertEqual(middle_light(g), "42")

    def test_ids_are_not_positions(self):
        # same example with IDs shifted: the middle must follow the shape, not the number
        shifted = "\n".join(
            "-".join([
                str(int(left) + 100),
                ",".join(str(int(x) + 100) for x in right.split(",")),
            ])
            for left, right in (ln.split("-") for ln in EXAMPLE.splitlines())
        )
        self.assertEqual(solve(shifted), "106")

    def test_line_order_does_not_matter(self):
        lines = EXAMPLE.splitlines()
        random.Random(1).shuffle(lines)
        self.assertEqual(solve("\n".join(lines)), "6")

    def test_edge_direction_does_not_matter(self):
        # 1-2 vs 2-1 describe the same wire; flip every line of a 3x3 and still get the middle
        g = parse_manual(EXAMPLE)
        flipped = "\n".join(f"{b}-{a}" for a in g for b in g[a])
        self.assertEqual(solve(flipped), "6")

    def test_trailing_newline(self):
        self.assertEqual(solve(EXAMPLE + "\n"), "6")


class TestGeneratedGrids(unittest.TestCase):
    def test_odd_sizes_match_expected_middle(self):
        rng = random.Random(2026)
        for n in [3, 5, 7, 9, 15, 31]:
            for _ in range(10):
                text, expected = make_manual(n, rng)
                with self.subTest(n=n):
                    self.assertEqual(solve(text), expected)

    def test_matches_brute_force_reference(self):
        rng = random.Random(6)
        for n in [3, 5, 7, 11]:
            text, _ = make_manual(n, rng)
            with self.subTest(n=n):
                self.assertEqual(solve(text), eccentricity_centre(parse_manual(text)))

    def test_large_grid_is_fast(self):
        text, expected = make_manual(101, random.Random(0))  # 10,201 lights
        self.assertEqual(solve(text), expected)


class TestPart2(unittest.TestCase):
    def test_example_light_7_lands_at_12_22(self):
        required = {"1": (11, 20), "2": (10, 22), "3": (12, 20)}
        self.assertEqual(locate(EXAMPLE, required, "7"), (12, 22))

    def test_example_full_layout(self):
        required = {"1": (11, 20), "2": (10, 22), "3": (12, 20)}
        placed = orient(parse_manual(EXAMPLE), required)
        self.assertEqual(len(set(placed.values())), 9)  # no two lights share a spot

    def test_local_coordinates_fill_the_grid(self):
        text, _ = make_manual(7, random.Random(3))
        coords = local_coordinates(parse_manual(text))
        self.assertEqual(set(coords.values()), {(x, y) for x in range(7) for y in range(7)})

    def test_neighbours_are_one_step_apart(self):
        text, _ = make_manual(9, random.Random(4))
        g = parse_manual(text)
        coords = local_coordinates(g)
        for a, links in g.items():
            for b in links:
                (ax, ay), (bx, by) = coords[a], coords[b]
                self.assertEqual(abs(ax - bx) + abs(ay - by), 1)

    def test_every_orientation_is_recovered(self):
        rng = random.Random(8)
        n = 11
        for sym in SYMMETRIES:
            text, _ = make_manual(n, rng)
            g = parse_manual(text)
            truth = {k: (sym(*v)[0] + 40, sym(*v)[1] + 25)
                     for k, v in local_coordinates(g).items()}
            lights = rng.sample(sorted(g), 4)
            required = {k: truth[k] for k in lights[:3]}
            with self.subTest(sym=SYMMETRIES.index(sym)):
                self.assertEqual(locate(text, required, lights[3]), truth[lights[3]])

    def test_impossible_requirements_raise(self):
        required = {"1": (0, 0), "2": (50, 50), "3": (1, 0)}
        with self.assertRaises(ValueError):
            orient(parse_manual(EXAMPLE), required)

    def test_real_input_places_required_lights(self):
        with open("data.txt") as f:
            g = parse_manual(f.read())
        placed = orient(g, REQUIRED)
        for light, pos in REQUIRED.items():
            self.assertEqual(placed[light], pos)
        self.assertIn("2026", placed)


if __name__ == "__main__":
    unittest.main(verbosity=2)
