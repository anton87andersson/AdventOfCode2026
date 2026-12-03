from pathlib import Path
from time import perf_counter


def read_input(filename):

    # Get the path to the input file
    path = Path(__file__).parent / filename

    # Read the file and split the content into separate rows
    return path.read_text().splitlines()


def get_trees(data):

    # Create an empty set to store all tree coordinates
    # Using a set makes it faster to check if a tree exists
    trees = set()

    # Loop through every row in the grid
    # y is the row index and row contains the characters
    for y, row in enumerate(data):

        # Loop through every character on the current row
        # x is the column index and char is the character
        for x, char in enumerate(row):

            # Check if the current position contains a tree
            if char == "#":

                # Save the tree coordinates as a tuple (x, y)
                trees.add((x, y))

    # Return the set containing all tree coordinates
    return trees


def star1(data):

    # Count the number of rows in the grid
    height = len(data)

    # Count the number of columns in the grid
    width = len(data[0])

    # Get all tree coordinates using our shared function
    trees = get_trees(data)

    # Counter for squares
    squares = 0

    # Each tree is considered a possible top-left corner
    for x, y in trees:

        # width - x - 1 calculates how far we can move right
        # height - y - 1 calculates how far we can move down
        #
        # A square must have equal side lengths,
        # so we choose the smallest of these two values
        #
        # We subtract 1 because indexing starts at 0
        max_distance = min(width - x - 1, height - y - 1)

        # Test all possible side lengths
        # d represents the current side length
        #
        # Start at 1 because a square must have a positive side length
        # Add 1 because range() does not include the stop value
        for d in range(1, max_distance + 1):

            # Calculate the top-right corner
            # Move d steps to the right
            top_right = (x + d, y)

            # Calculate the bottom-left corner
            # Move d steps down
            bottom_left = (x, y + d)

            # Calculate the bottom-right corner
            # Move d steps right and d steps down
            bottom_right = (x + d, y + d)

            # Check if all three remaining corners contain trees
            # The top-left corner is already a known tree
            if (
                top_right in trees
                and bottom_left in trees
                and bottom_right in trees
            ):

                # All four corners contain trees
                # Increase the square counter by 1
                squares += 1

    # Return the total number of grid-aligned squares
    return squares


def star2(data):

    # Get all tree coordinates using our shared function
    trees = get_trees(data)

    # Counter for squares
    squares = 0

    # Select the first tree (corner A)
    for x1, y1 in trees:

        # Select the second tree (corner B)
        for x2, y2 in trees:

            # Skip if both trees are the same tree
            if (x1, y1) == (x2, y2):
                continue

            # Calculate the horizontal movement from A to B
            dx = x2 - x1

            # Calculate the vertical movement from A to B
            dy = y2 - y1

            # Rotate the movement 90 degrees clockwise
            # Swap dx and dy and change the sign of dy
            rotated_dx = -dy
            rotated_dy = dx

            # Calculate corner C by moving from corner B
            # using the rotated movement
            corner_c = (x2 + rotated_dx, y2 + rotated_dy)

            # Calculate corner D by moving from corner A
            # using the same rotated movement
            corner_d = (x1 + rotated_dx, y1 + rotated_dy)

            # Check if both remaining corners contain trees
            # We already know that A and B contain trees
            if corner_c in trees and corner_d in trees:

                # All four corners contain trees
                # Increase the square counter by 1
                squares += 1

    # Every square is found four times, once from each corner
    # Divide by 4 to count every square only once
    return squares // 4


def main():

    # Read the input from text file
    data = read_input("input.txt")

    # Header for the output
    print(f"  ----- Day 3 of AOC 2026 ----- ")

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