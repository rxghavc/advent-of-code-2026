"""
Day 8, Part 1: Word Pass

The password is hidden inside a much longer string that grows out of a short
seed. On each step N (starting at 1), take the N letters that start at the Nth
letter of the string, reverse them, and add them to the end. The input gives
the seed, where the password starts (counting from 1) and how long it is. The
job is to read the password out of the extended string.

My approach:
  - Just do what the puzzle says. Keep the string in currentString and keep
    adding to the end of it, one step at a time.
  - Step i copies the i letters starting at letter i. Letters are counted from
    1 in the puzzle but Python counts from 0, so that is the slice
    [i-1 : i-1+i].
  - Steps only ever add to the end, so the letters already there never change.
    That means I can stop as soon as the string is long enough to hold the last
    letter of the password, which is letter passwordStart + passwordLength - 1.
  - Then the password is the slice of passwordLength letters starting at
    passwordStart.
  - The input lines have labels in front ("Seed: abc"), so the main block
    splits each line on the colon and keeps the part after it.

This builds the whole string, so it is only practical when the password start
is small. Part 2 moves the start so far along that this is impossible.
"""


def generatePassword(seed, passwordStart, passwordLength):
    """
    Builds the extended string step by step and returns the password, which is
    passwordLength letters starting at letter passwordStart (counted from 1).

    The loop:
      1. currentLength is how long the string is now, and i is the number of
         the step about to happen, starting at 1.
      2. While the string is shorter than passwordStart + passwordLength - 1
         letters, it isn't long enough to contain the whole password yet.
      3. Step i: lettersToCopy is the i letters starting at letter i, which is
         currentString[i-1:i-1+i]. Reversing it with [::-1] and adding it to
         the end of currentString makes the string longer.
      4. Update currentLength, and add 1 to i for the next step.

    Once the loop ends, the password is cut out with the same 1-based to
    0-based shift: currentString[passwordStart-1 : passwordStart+passwordLength-1].

    The loop can overshoot the end of the password by up to a step's worth of
    letters, which doesn't matter because the slice only takes what it needs.
    """
    currentString = seed
    currentLength = len(currentString)
    i = 1

    while currentLength < passwordStart + passwordLength - 1:
        lettersToCopy = currentString[i-1:i-1+i]
        currentString += lettersToCopy[::-1]
        currentLength = len(currentString)
        i += 1

    password = currentString[passwordStart - 1:passwordStart + passwordLength - 1]
    return password

if __name__ == '__main__':
    with open('data.txt') as f:
        instructions = [line.strip() for line in f.readlines() if line.strip()]
        seed = instructions[0].split(':')[1].strip()
        passwordStart = int(instructions[1].split(':')[1])
        passwordLength = int(instructions[2].split(':')[1])
    facilityPassword = generatePassword(seed, passwordStart, passwordLength)
    print(f"The password for the facility is: {facilityPassword}")
