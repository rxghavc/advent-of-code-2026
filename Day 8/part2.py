"""
Day 8, Part 2: Word Pass (the real security protocol)

The warden rejects the password because the Elves forgot a change: add
100000000000000 to the "Password start" value. The job is the same as Part 1,
reading the password out of the extended string, but starting about 10^14
letters in.

My approach:
  - Part 1's way is out. Building a string that long would need around 100 TB
    of memory, and it would never finish.
  - The string only ever gets added to at the end, so every letter that is
    added is a copy of a letter that was already there. That means a letter
    can be found by following it back to where it was copied from, then where
    that one was copied from, and so on until it lands inside the seed.
  - To follow one step back I need to know which step created a position, and
    that comes straight from the rules without building anything. Step n adds
    exactly n letters, so the length after step n is
    len(seed) + n(n+1)/2. Solving for the smallest n whose length reaches the
    position is a quadratic, so isqrt finds it directly instead of looping.
  - Within that step's new letters, the position is the kth of n. Step n copied
    letters n..2n-1 reversed, so the kth new letter came from letter 2n-k.
  - 2n-k is at most about 2n, and n is only about the square root of 2 times
    the position, so each round takes roughly a square root of the position.
    10^14 shrinks to 10^7, then 10^4, then a few hundred, then the seed. It is
    about 6 rounds per letter, and the password needs only 16 or so letters.
  - The offset is added in the main block, so data.txt stays as it was in
    Part 1.

part3.py is a small demo that builds the string for a tiny seed and checks
these lookups against it.
"""
from math import isqrt

OFFSET = 100000000000000


def letterAt(seed, position):
    """
    Returns the letter at a position (counted from 1) of the extended string,
    without building the string.

    While position is past the end of the seed, it must have been added by some
    step, so follow it back:
      1. extra is how far past the seed the position is. The length after step
         n is seedLength + n(n+1)/2, so the step that created this position is
         the smallest n with n(n+1)/2 >= extra. isqrt gives that n directly,
         and if rounding down left it one short, add 1.
      2. lengthBeforeStep is the length when that step began, which is
         seedLength + n(n-1)/2. Then k = position - lengthBeforeStep says which
         of the step's n new letters this is, from 1 to n.
      3. Step n copied the n letters starting at letter n, reversed. Reversing
         means the kth new letter is the (n-k+1)th letter of those, which is
         letter n + (n-k) = 2n - k. That earlier letter is the one to look at
         now, so position becomes 2n - k.

    The loop ends when position is inside the seed, where the letter can just
    be read off with seed[position - 1].

    This assumes the seed is at least 3 letters long. With a shorter seed an
    early step would try to copy letters that don't exist yet.
    """
    seedLength = len(seed)

    while position > seedLength:
        # Length of the string after step n is seedLength + n(n+1)/2.
        # Find the step n that created this position (smallest n with length >= position).
        extra = position - seedLength
        n = (isqrt(8 * extra + 1) - 1) // 2
        if n * (n + 1) // 2 < extra:
            n += 1

        # k = which letter (1..n) of step n's appended block this position is
        lengthBeforeStep = seedLength + n * (n - 1) // 2
        k = position - lengthBeforeStep

        # Step n copied the n letters starting at letter n, reversed.
        # The kth appended letter is the (n-k+1)th of those, i.e. letter n + (n-k) = 2n-k
        position = 2 * n - k

    return seed[position - 1]


def generatePassword(seed, passwordStart, passwordLength):
    """
    Returns the password: the passwordLength letters starting at letter
    passwordStart (counted from 1), each found with letterAt.

    It has the same inputs and the same result as Part 1's generatePassword, so
    the two can be compared on any small input. The difference is that this one
    never builds the string, which is what lets passwordStart be 10^14 or more.
    Each letter takes a handful of rounds, so the cost is tiny and grows only
    with passwordLength.
    """
    return ''.join(letterAt(seed, passwordStart + i) for i in range(passwordLength))


if __name__ == '__main__':
    with open('data.txt') as f:
        instructions = [line.strip() for line in f.readlines() if line.strip()]
        seed = instructions[0].split(':')[1].strip()
        passwordStart = int(instructions[1].split(':')[1])
        passwordLength = int(instructions[2].split(':')[1])
    facilityPassword = generatePassword(seed, passwordStart + OFFSET, passwordLength)
    print(f"The password for the facility is: {facilityPassword}")
