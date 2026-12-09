"""
Day 5, Part 1: Rhythmic Factory

The fancy microwave starts on 0 and has a few unusual buttons (append a number,
multiply, divide, replace a digit, octal, backspace). The job is to find every
number reachable with at most three button presses and add them up, counting
each distinct number once.

My approach:
  - Think of each screen value as a state and each button as a move from one
    state to another. That makes this a graph search, and BFS fits because it
    explores level by level: level 0 is the starting 0, level 1 is everything
    one press away, and so on.
  - Each button is applied by press(state, button). The named buttons (oct and
    bksp) are checked first, otherwise they would fall through to the "append"
    branch and crash. Numbers are kept as strings where it matters, so a button
    like [99] appends both digits, and int() at the end drops any leading zeros
    (101 with [1->0] gives 000, which is just 0).
  - The queue holds (state, presses). A state is only expanded while presses is
    below max_presses, which is what limits the search to three presses.
  - visited is a set of every value found so far. BFS reaches each value at its
    fewest presses first, so a value is never worth revisiting. Because the
    starting 0 counts as "no buttons pushed", it goes in visited from the start.
  - Once the queue is empty, visited is exactly the set of reachable numbers,
    and the answer is sum(visited). Using a set means a number that can be made
    in several ways is only added once.
"""
import re
from collections import deque


def append_digit(state, digits):
    """
    Handles a button like [9] or [99], which types digits onto the end of the
    screen value.

    The screen value is turned into a string, the button's digits are stuck on
    the end, and the result goes back through int(). Keeping the button as a
    string is what makes a multi-digit button like [99] work, so 5 becomes 599
    and not 5 + 99. Appending to 0 gives "0" + "9" = "09", and int() turns that
    into 9, which matches the puzzle's rule that pressing 9 on a 0 screen shows
    9.
    """
    return int(str(state) + digits)


def multiply(state, factor):
    """
    Handles a button like [*9]. The screen value is multiplied by the number
    after the star. It takes factor as an int, so press() does the converting
    from the label before calling this.
    """
    return state * factor


def divide(state, divisor):
    """
    Handles a button like [/2]. The screen only holds whole numbers, so this is
    floor division (//) and any remainder is thrown away: 7 divided by 2 gives
    3, not 3.5. It takes divisor as an int, converted by press().
    """
    return state // divisor


def replace_digit(state, old, new):
    """
    Handles a button like [1->9], which swaps every digit "old" on the screen
    for "new".

    The screen value is turned into a string so str.replace can swap every
    matching digit at once, then int() turns it back into a number. old and new
    stay as strings the whole way through. int() also drops any leading zeros,
    so 101 with [1->0] becomes "000", which is just 0.
    """
    return int(str(state).replace(old, new))


def to_octal(state):
    """
    Handles the [oct] button, which shows the screen value written in base 8.

    oct() returns a string like "0o17", so [2:] cuts off the "0o" prefix, and
    int() reads the remaining digits as a normal base 10 number. So 15 becomes
    17 on the screen, because 15 is 17 in octal.
    """
    return int(oct(state)[2:])


def backspace(state):
    """
    Handles the [bksp] button, which removes the last digit.

    Floor dividing by 10 does exactly that without any string work: 1234
    becomes 123, and a single digit like 7 becomes 0.
    """
    return state // 10


def press(state, button):
    """
    Works out what the screen shows after pressing one button. This is the one
    place that knows what every button label means, so the search below never
    has to look at a label itself.

    The brackets are stripped first, so "[*9]" and "*9" both work. After that
    the label is checked in a deliberate order:
      1. "oct" and "bksp" come first. They are plain words, so if I checked the
         append case first they would be treated as digits and crash in int().
      2. A label containing "->" is a replace button, split into old and new.
      3. A label starting with "*" is multiply and one starting with "/" is
         divide. The number after the symbol is turned into an int.
      4. Whatever is left must be digits, so it is an append button.

    Each case just hands off to its own small function above and returns the
    new screen value.
    """
    label = button.strip("[]")
    if label == 'oct':
        return to_octal(state)
    if label == 'bksp':
        return backspace(state)
    if '->' in label:
        old, new = label.split('->')
        return replace_digit(state, old, new)
    if label.startswith('*'):
        return multiply(state, int(label[1:]))
    if label.startswith('/'):
        return divide(state, int(label[1:]))
    return append_digit(state, label)


def get_next_states(state, buttons):
    """
    Gives every value the screen can show one press after "state".

    It presses each button once and collects the results in a set, so two
    buttons that lead to the same number only count once. This is the
    "neighbours" step of the graph search, and Part 2 imports it as well so
    both parts share the same button logic.
    """
    return {press(state, button) for button in buttons}


def sum_reachable_numbers(buttons, max_presses):
    """
    Adds up every number the screen can reach in at most max_presses presses,
    counting each distinct number once. This is the BFS from the approach
    above.

    visited starts as {0} because the screen starts on 0 with no buttons
    pressed, and the queue starts with (0, 0), meaning "value 0 after 0
    presses". Then, until the queue is empty:
      1. Take the oldest (state, presses) pair off the front.
      2. If presses is still below max_presses, get every value one press
         away. Any that are not in visited yet are added to visited and queued
         with presses + 1.
      3. If presses has reached max_presses, nothing is queued, which is what
         stops the search going past three presses.

    Because BFS handles the fewest-press values first, a number is always
    queued at its smallest press count. Skipping anything already in visited is
    therefore safe. At the end visited holds exactly the reachable numbers, and
    sum(visited) is the answer.
    """
    visited = {0}
    queue = deque([(0, 0)])

    while queue:
        state, presses = queue.popleft()

        if presses < max_presses:
            for next_state in get_next_states(state, buttons):
                if next_state not in visited:
                    visited.add(next_state)
                    queue.append((next_state, presses + 1))

    return sum(visited)


def reachable_sum(buttons, max_presses=3):
    """
    The name the tests (and the rest of the code) call. It just passes
    everything to sum_reachable_numbers, with max_presses defaulting to the
    puzzle's limit of three presses.
    """
    return sum_reachable_numbers(buttons, max_presses)


def parse_buttons(text):
    """
    Pulls the button labels out of the puzzle input.

    Each button is written inside square brackets, so the regex \\[[^\\]]+\\]
    finds every "[" followed by one or more non-"]" characters followed by "]".
    findall keeps the brackets on, which is fine because press() strips them.
    This also means it doesn't matter how the buttons are laid out across
    lines, since it only looks for the bracketed pieces.
    """
    return re.findall(r"\[[^\]]+\]", text)


if __name__ == "__main__":
    with open('data.txt') as file:
        buttons = parse_buttons(file.read())
    print("Sum of reachable numbers:", reachable_sum(buttons))
