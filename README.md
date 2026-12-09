# Advent of Code 2026 🎄

My Python solutions to [Advent of Code 2026](https://adventofcode.com/2026).

Most years I start strong, then skip ahead or give up on the harder puzzles. This year the goal is simple: **finish every puzzle**.

## Progress

| Day | Puzzle | Part 1 | Part 2 | Core idea |
| --- | ------ | :----: | :----: | --------- |
| [1](Day%201) | Dusty Shed | ✅ | ✅ | Frequency counting, top-3 with `heapq` |
| [2](Day%202) | Fulminating Farmland | ✅ | ✅ | Modular arithmetic on a looping track |
| [3](Day%203) | Foggy Forest | ✅ | ✅ | Grid search for squares, then rotated squares via edge vectors |
| [4](Day%204) | Perilous Pier | ✅ | ✅ | Smallest repeating pattern with wildcards |
| [5](Day%205) | Rhythmic Factory | ✅ | ✅ | BFS over reachable calculator states |
| [6](Day%206) | Obscured Airfield | ✅ | ✅ | Graph reconstruction, BFS from the corners |
| [7](Day%207) | Lava Flows | ✅ | ✅ | Parsing with regex, resolving dependencies in passes |
| [8](Day%208) | Word Pass | ✅ | ✅ | String simulation, then skipping ahead for huge offsets |
| [9](Day%209) | Peaceful Parlor | ✅ | ✅ | Constraint elimination on a grid of pipe shapes |

## How I work

1. **Whiteboard first.** I work through the puzzle on paper or my whiteboard until I can reproduce the number for each example by hand.
2. **Pseudocode.** I plan the implementation before touching the keyboard.
3. **Python.** I write the solution, then run it against the examples before the real input.

## A note on AI

If the code and docstrings here look AI-generated, here is where the line sits. **Every solution is my own thinking.** I sometimes use AI for a hint when I'm stuck, to help fix a broken piece, or to sanity-check my reasoning.

I also use it for two supporting jobs:

- generating test files that check my solutions against the puzzle examples, and
- turning my messy whiteboard notes into the clear explanations in each docstring, so others can follow my approach.

**I'm doing this to get better at coding and problem-solving, which I love, so the thinking stays mine.** I'm not competing on any leaderboard; it's just a fun puzzle I want to try each day.

## Repository layout

```
Day N/
├── instructions.txt   # puzzle description
├── data.txt           # my puzzle input
├── part1.py           # Part 1 solution, with the approach explained in the docstring
├── part2.py           # Part 2 solution
└── run_tests.py       # unit tests built from the puzzle examples (and extra edge cases)
```

## Running a solution

Requires Python 3.13 (see [.python-version](.python-version)). There are no third-party dependencies.

Scripts read their input using a path relative to this folder, so run them **from the repository root**:

```bash
python "Day 1/part1.py"
python "Day 1/part2.py"
```

To run a day's tests, run them from inside that day's folder, since the tests import `part1` and `part2` directly:

```bash
cd "Day 5"
python run_tests.py
```
