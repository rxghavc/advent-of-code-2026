"""
Day 2, Part 2: Fulminating Farmland

Now the instructions can be rearranged. The goal is to reorder them
so the robot travels as far as possible.

Because the order no longer matters, all I really need to know is how many
instructions of each color I have to spend. So I don't build a rearranged
program at all. I just count the colors and spend them one at a time.

My approach:
  - color_count is a dictionary that counts how many instructions of each
    color the program has, e.g. {"r": 2, "o": 0, "y": 2, ...}. Using up an
    instruction means subtracting 1 from its count.
  - color_to_index is a dictionary that gives each color's position in the
    loop "roygbv", same as Part 1.
  - robot_position remembers where the robot is.

Each step (a greedy approach), I:
  1. Look at only the colors whose count is still above 0.
  2. Work out the distance the robot would travel for each of them, in a
     small dictionary called options (a distance of 0 counts as 6).
  3. Pick the color with the biggest distance, because that is the Elves'
     trick: always take the furthest move available.
  4. Add that distance to my total, move robot_position, and subtract 1
     from that color's count.

I repeat until every count has reached 0, meaning every instruction has been
used. The answer is the running total.
"""


def calculate_max_distance(program):
    """
    Works out the furthest the robot can possibly walk if the instructions can
    be used in any order, and returns that distance. It never builds the
    rearranged program, it just spends the instructions one at a time.

    color_count says how many instructions of each color are left to use, and
    color_to_index gives each color's position in the loop "roygbv". The robot
    starts at position 0 (red) with a total of 0.

    While any color still has instructions left:
      1. Build options, a dictionary from each color that still has a count
         above 0 to how far the robot would walk to reach it. That is
         (position - robot_position) % 6, with a 0 counted as a full lap of 6,
         the same as in Part 1.
      2. Pick the color with the biggest distance. This is the greedy step:
         always take the furthest move that is available right now.
      3. Add that distance to the total, move robot_position forward by it
         (wrapping with % 6), and use up one instruction of that color by
         subtracting 1 from its count.

    The loop ends when every count has reached 0, which means every
    instruction has been used exactly once. The total at that point is the
    answer.
    """
    pattern = "roygbv"

    color_count = {color: program.count(color) for color in pattern}
    color_to_index = {color: i for i, color in enumerate(pattern)}

    robot_position = 0
    total_distance = 0

    while any(color_count.values()):
        options = {
            color: (color_to_index[color] - robot_position) % len(pattern) or len(pattern)
            for color in pattern
            if color_count[color] > 0
        }

        best_color = max(options, key=options.get)
        distance = options[best_color]

        total_distance += distance
        robot_position = (robot_position + distance) % len(pattern)
        color_count[best_color] -= 1

    return total_distance

with open("data.txt") as file:
    program = file.read().strip()
distance = calculate_max_distance(program)
print(f"Total distance traveled by the robot: {distance}")
