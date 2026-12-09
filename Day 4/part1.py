"""
Day 4, Part 1: Perilous Pier

Each line is a damaged barcode made of r, o, y, g, b, v and ? (unreadable). The
printer takes a list of instructions (colors) and repeats it until the barcode
is long enough. The job is to find the fewest instructions for each barcode,
where a ? can be printed as any color, then add them all up.

My approach:
  - The instructions repeat, so the barcode is really just one short pattern
    of length p, over and over. I'm looking for the smallest p that works.
  - With a pattern of length p, position i in the barcode always gets the
    pattern's color at i % p. So every position with the same i % p must end
    up the same color.
  - A ? can be any color, so it never causes a problem. Only the known colors
    matter.
  - seen is a dictionary from "i % p" to the first known color I found there.

For each barcode, I try p = 1, 2, 3 ... and for each p I:
  1. Go through the barcode one position at a time and skip any ?.
  2. Use seen.setdefault(i % p, color) to store the color the first time I see
     that slot, or get back the color that was already stored.
  3. If the stored color is different from the current one, two known colors
     are fighting over the same slot, so this p fails and I move on to p + 1.
  4. If I get to the end with no fights, p works. It is the smallest because I
     started from 1, so I add it to the total.

p = len(barcode) always works (every slot holds one position), so the loop
always finds an answer. A fully ??? barcode works at p = 1, which matches the
puzzle saying it costs one instruction, not zero.

The answer is the total once every barcode has been done.
"""


def min_instructions(barcode):
    """
    Returns the fewest instructions the printer needs to produce one barcode,
    where a ? can be printed as any color.

    It tries every possible length p of the repeating instruction pattern,
    starting from 1, and returns the first one that works. For each p:
      1. seen starts empty. It will map "i % p" to the first known color found
         in that slot of the pattern.
      2. Go through the barcode one position at a time, and skip any ?, because
         a ? never causes a problem.
      3. seen.setdefault(i % p, color) stores the color if the slot is empty, or
         gives back the color that is already there. If that stored color is
         different from this one, two known colors want the same slot, so this
         p can't work. works is set to False and the loop stops early.
      4. If the whole barcode is read with no fights, p works and is returned.

    Because p starts at 1 and counts up, the first p that works is the smallest.
    p = len(barcode) always works, since then every position has its own slot.
    The final "return 1" is only reached for an empty barcode.
    """
    for p in range(1, len(barcode) + 1):
        seen = {}
        works = True

        for i, color in enumerate(barcode):
            if color == '?':
                continue
            if seen.setdefault(i % p, color) != color:
                works = False
                break

        if works:
            return p

    return 1


def total_instructions(file_path):
    """
    Reads the barcodes from file_path, one per line, and returns the total of
    min_instructions over all of them, which is the answer for Part 1.

    Each line has its newline and any stray spaces stripped off. Empty lines are
    skipped, so a blank line at the end of the file is not counted as a barcode
    that needs an instruction.
    """
    with open(file_path, 'r') as file:
        barcodes = [line.strip() for line in file.readlines()]

    total = 0
    for barcode in barcodes:
        if barcode:
            total += min_instructions(barcode)

    return total


if __name__ == "__main__":
    result = total_instructions('data.txt')
    print("Total number of instructions:", result)
