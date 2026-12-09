"""
Day 4, Part 2: Perilous Pier

The file was never a list of barcodes. It is one giant barcode that has had
newlines stuck in it. The job is to remove the newlines, join everything into
one long string, and find the fewest instructions that make the printer
produce it.

My approach:
  - This is the same problem as Part 1, just on one very long barcode, so I
    reuse min_instructions from part1.py instead of writing it again.
  - To build the barcode I read every line, strip off the newline (and any
    stray spaces), and join them all together with "".join.
  - min_instructions then tries p = 1, 2, 3 ... and the first p where no two
    known colors fight over the same slot (i % p) is the answer.

Why this is still fast: for most p, a fight shows up within the first few
positions, so the check stops early and I move on. Only the p that really works
(or is close to working) has to go through the whole string.

The answer is that one number.
"""

from part1 import min_instructions


def giant_barcode(file_path):
    """
    Reads the file and joins every line into one long barcode string.

    The newlines were never part of the barcode, so each line has its newline
    and any stray spaces stripped off, and the pieces are joined together with
    "".join. Doing it in one join is quicker than adding to a string line by
    line, which matters when the barcode is very long.
    """
    with open(file_path, 'r') as file:
        return "".join(line.strip() for line in file.readlines())


def total_instructions(file_path):
    """
    The whole of Part 2 in one call. It builds the one giant barcode from the
    file and passes it to Part 1's min_instructions, which finds the shortest
    repeating pattern that produces it. The name matches Part 1's function even
    though there is now only one barcode to add up.
    """
    return min_instructions(giant_barcode(file_path))


if __name__ == "__main__":
    result = total_instructions('data.txt')
    print("Fewest instructions for the giant barcode:", result)
