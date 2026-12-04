from pathlib import Path
from time import perf_counter

def read_input(filename):

    # Get the path to the input file
    path = Path(__file__).parent / filename

    # Read the file and split the content into separate rows
    return path.read_text().splitlines()

def find_min_instructions(barcode):

    # Get the length of the barcode
    length = len(barcode)

    # Test all possible pattern lengths, starting with 1
    for pattern_length in range(1, length + 1):

        # Create an empty dictionary for the current pattern
        pattern = {}

        # Assume the current pattern is valid
        valid = True

        # Loop through every color in the barcode
        for index, color in enumerate(barcode):

            # Skip unknown colors
            if color == "?":
                continue

            # Calculate the position in the repeating pattern
            pattern_index = index % pattern_length

            # Check for conflicting colors
            if pattern_index in pattern and pattern[pattern_index] != color:
                valid = False
                break

            # Store the color at the current pattern position
            pattern[pattern_index] = color

        # Return the shortest valid pattern length
        if valid:
            return pattern_length

def star1(data):

    total = 0

    # Loop through every barcode
    for barcode in data:

        # Find the minimum number of instructions
        instructions = find_min_instructions(barcode)

        # Add the instructions to the total
        total += instructions

    return total

def star2(data):

    # Join all rows into one long barcode
    barcode = "".join(data)

    # Find the minimum number of instructions
    instructions = find_min_instructions(barcode)

    return instructions

def main():

    # Read the input from text file
    data = read_input("input.txt")

    # Header for the output
    print(f"  ----- Day 4 of AOC 2026 ----- ")

    # Run the program
    for aoc_part in (star1, star2):

        # Start the counter
        start = perf_counter()

        # Get the result from the functions for each star
        result = aoc_part(data)

        # Stop counter, and save the result for time
        elapsed = perf_counter() - start

        # Print out the result
        print(f"* {aoc_part.__name__}: {result}")
        print(f"Code runtime: {elapsed * 1000:.3f} ms")


# Check if this file is being run directly
# Prevent main() from running automatically when imported
if __name__ == "__main__":
    main()