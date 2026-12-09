"""
Day 5, Part 2: Rhythmic Factory (unlimited presses)

Same microwave, but now there is no limit on button presses. The catch is that
the screen can only show four digits, and a button that would push the value
past four digits does nothing. The job is to sum every number reachable with
any number of presses.

My approach:
  - It's the same BFS as Part 1, and I reuse its button logic (get_next_states
    and parse_buttons) by importing it instead of copying it.
  - The only change is the stopping rule. Part 1 stopped at three presses, so
    it needed a presses counter. Here the queue just holds the state, and the
    search ends by itself once there are no new numbers left to find.
  - That is guaranteed to finish because of the four-digit limit: there are
    only 10,000 possible screen values (0 to 9999), and visited stops any value
    from being queued twice.
  - An overflowing press "does nothing", which leaves the screen on a value we
    have already visited. So instead of modelling that, I just skip any
    next_state that is LIMIT (10,000) or more. The result is the same.
  - The answer is sum(visited) once the queue is empty.
"""
from collections import deque

from part1 import get_next_states, parse_buttons

LIMIT = 10_000


def sum_reachable_numbers_unlimited(buttons):
    """
    Adds up every number the screen can reach with any number of presses, as
    long as it never needs more than four digits.

    This is the same BFS as Part 1's sum_reachable_numbers, with the press
    counter taken out. visited starts as {0} and the queue starts with just 0.
    Until the queue is empty:
      1. Take the oldest value off the front.
      2. Get every value one press away using Part 1's get_next_states.
      3. Keep a value only if it is below LIMIT and not already in visited.
         Those get added to visited and queued.

    The LIMIT check is how the four-digit rule works. A press that would
    overflow does nothing in the puzzle, which leaves the screen on a value
    that is already in visited, so skipping it gives the same result without
    having to model "doing nothing". There are only 10,000 values below LIMIT
    and visited stops any of them being queued twice, so the loop is
    guaranteed to end. At that point visited is every reachable number, and
    sum(visited) is the answer.
    """
    visited = {0}
    queue = deque([0])

    while queue:
        state = queue.popleft()

        for next_state in get_next_states(state, buttons):
            if next_state < LIMIT and next_state not in visited:
                visited.add(next_state)
                queue.append(next_state)

    return sum(visited)


def reachable_sum_unlimited(buttons):
    """
    The name the tests call for Part 2. It just passes the buttons to
    sum_reachable_numbers_unlimited, and exists so Part 2 has the same kind of
    entry point as reachable_sum in Part 1.
    """
    return sum_reachable_numbers_unlimited(buttons)


if __name__ == "__main__":
    with open('data.txt') as file:
        buttons = parse_buttons(file.read())
    print("Sum of reachable numbers with unlimited presses:", reachable_sum_unlimited(buttons))
