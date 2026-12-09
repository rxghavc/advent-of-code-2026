import glob
import os

from part1 import count_squares as count_aligned
from part2 import count_squares as count_rotated

# Look for tests/ next to this file, so it works from any folder
tests_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tests')

passed = 0
failed = 0

for path in sorted(glob.glob(os.path.join(tests_dir, '*.txt'))):
    name = os.path.basename(path)

    # "two_a_expect2.txt" -> split on "_expect" -> ["two_a", "2.txt"] -> 2
    expected = int(name.split('_expect')[1].replace('.txt', ''))

    # Files starting with "rotated_" are Part 2 tests, everything else is Part 1
    if name.startswith('rotated_'):
        actual = count_rotated(path)
    else:
        actual = count_aligned(path)

    if actual == expected:
        passed += 1
        print(f"PASS  {name}")
    else:
        failed += 1
        print(f"FAIL  {name}: expected {expected}, got {actual}")

print(f"\n{passed} passed, {failed} failed")
