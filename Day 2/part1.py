"""
Day 2, Part 1: Fulminating Farmland

The waypoints repeat in a loop of six colors: r, o, y, g, b, v. The robot
starts on red and follows the program one instruction at a time. Each
instruction is a color, and the robot walks forward to the next waypoint of
that color.

My approach:
  - I store the loop as a string, "roygbv", so each color has a position
    from 0 (red) to 5 (violet).
  - I use a dictionary (color_to_index) to look up a color's position
    instantly, instead of searching the string every time.
  - I keep one number, robot_position, to remember where the robot is in
    the loop.

For each instruction, I:
  1. Look up the target color's position in the dictionary.
  2. Work out the steps forward: (target position - robot position) % 6.
     The % 6 handles the loop wrapping back around to red.
  3. If that comes out as 0, the robot is already on that color, so it has
     to go a full lap: 6 steps, not 0.
  4. Add the steps to my running total and move robot_position there.

The answer is the running total once I've gone through the whole program.
"""


def calculate_distance(program):
    """
    Works out the total distance the robot walks while following the program in
    the order it is written, and returns that total.

    pattern is the loop of waypoints and color_to_index gives each color's
    position in it, from 0 (red) to 5 (violet). robot_position starts at 0
    because the robot starts on red, and total_distance starts at 0.

    For each color in the program:
      1. Look up the color's position.
      2. The steps forward are (position - robot_position) % 6. The % is what
         makes the loop wrap round, so going from violet to orange is 2 steps
         and not -4.
      3. If that is 0 the robot is already standing on that color, but it has
         to walk to the next waypoint of that color, which is a full lap. The
         "or len(pattern)" turns that 0 into 6.
      4. Add the steps to total_distance and move robot_position forward by
         them, wrapping with % 6 so it stays between 0 and 5.

    The program is only ever read one color at a time, so it can be any length.
    """
    pattern = "roygbv"
    robot_position = 0
    total_distance = 0

    color_to_index = {color: i for i, color in enumerate(pattern)}

    for color in program:
        current_color_index = color_to_index[color]
        distance = (current_color_index - robot_position) % len(pattern) or len(pattern)
        total_distance += distance
        robot_position = (robot_position + distance) % len(pattern)
    
    return total_distance

with open("data.txt") as file:
    program = file.read().strip()
distance = calculate_distance(program)
print(f"Total distance traveled by the robot: {distance}")
