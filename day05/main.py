from pathlib import Path
from time import perf_counter
from collections import deque

def read_input(filename):

    # Get the path to the input file
    path = Path(__file__).parent / filename

    # Read the file and split the content into separate buttons
    return path.read_text().split()

def apply_button(number, button):

    # Remove the brackets from the button
    button = button[1:-1]

    # Remove the last digit
    if button == "bksp":
        return number // 10

    # Multiply the current number
    if button.startswith("*"):
        multiplier = int(button[1:])
        return number * multiplier

    # Divide the current number
    if button.startswith("/"):
        divisor = int(button[1:])
        return number // divisor

    # Append digits to the current number
    if button.isdigit():
        return int(str(number) + button)

    # Replace all matching digits
    if "->" in button:
        old, new = button.split("->")
        return int(str(number).replace(old, new))

    # Convert the number to octal digits
    if button == "oct":
        return int(oct(number)[2:])
    
def star1(data):

    # Store all unique numbers found
    numbers = {0}

    # Store the current possible display values
    current = {0}

    # Repeat for three button presses
    for _ in range(3):

        # Store the results of the next button press
        next_numbers = set()

        # Loop through all current display values
        for number in current:

            # Loop through all available buttons
            for button in data:

                # Apply the button to the current number
                result = apply_button(number, button)

                # Store the result in both sets
                numbers.add(result)
                next_numbers.add(result)

        # Prepare for the next button press
        current = next_numbers

    # Return the sum of all unique numbers
    return sum(numbers)

def star2(data):

    # Store all unique numbers found
    numbers = {0}

    # Store the current possible display values
    current = {0}

    # Continue while there are new numbers
    while current:

        # Store new numbers
        next_numbers = set()

        # Loop through all current display values
        for number in current:

            # Loop through all available buttons
            for button in data:

                # Apply the button to the current number
                result = apply_button(number, button)

                # Maximum number of digits on the display
                max_digits = 4

                # Calculate the highest possible display value
                max_value = 10 ** max_digits - 1

                # Skip numbers with more than four digits
                if result > max_value:
                    continue

                # Skip numbers that have already been found
                if result in numbers:
                    continue

                # Store the new number
                numbers.add(result)
                next_numbers.add(result)

        # Prepare for the next button press
        current = next_numbers

    # Return the sum of all unique numbers
    return sum(numbers)

# OPTIMIZATION TIME #
# Star 2 originally took around 20 ms to execute,
# so I decided to optimize the code and reduce the runtime.
#
# * star2: ####### (hidden)
# Code runtime: 20.361 ms
#
# * star2_optimized: ####### (hidden)
# Code runtime: 6.301 ms
#
# 3.23x as fast, with a 69.05% reduction in runtime!

def prepare_buttons(data):

    # Store the prepared button operations
    operations = []

    for button in data:

        # Remove the brackets
        button = button[1:-1]

        # Remove the last digit
        if button == "bksp":
            operations.append(lambda n: n // 10)

        # Multiply the current number
        elif button.startswith("*"):
            multiplier = int(button[1:])
            operations.append(lambda n, m=multiplier: n * m)

        # Divide the current number
        elif button.startswith("/"):
            divisor = int(button[1:])
            operations.append(lambda n, d=divisor: n // d)

        # Append digits using arithmetic
        elif button.isdigit():
            value = int(button)
            factor = 10 ** len(button)
            operations.append(lambda n, v=value, f=factor: n * f + v)

        # Replace all matching digits
        elif "->" in button:
            old, new = button.split("->")
            operations.append(
                lambda n, o=old, r=new: int(str(n).replace(o, r))
            )

        # Convert the number to octal digits
        elif button == "oct":
            operations.append(lambda n: int(oct(n)[2:]))

    return operations


def star2_optimized(data):

    # Maximum number of digits on the display
    max_digits = 4

    # Calculate the highest possible display value
    max_value = 10 ** max_digits - 1

    # Prepare all button operations
    operations = prepare_buttons(data)

    # Store all unique numbers found
    numbers = {0}

    # Store the current possible display values
    current = {0}

    # Continue while there are new numbers
    while current:

        # Store new numbers
        next_numbers = set()

        # Loop through all current display values
        for number in current:

            # Loop through all prepared operations
            for operation in operations:

                # Execute the prepared operation
                result = operation(number)

                # Skip numbers that exceed the display limit
                if result > max_value:
                    continue

                # Skip numbers that have already been found
                if result in numbers:
                    continue

                # Store the new number
                numbers.add(result)
                next_numbers.add(result)

        # Prepare for the next button press
        current = next_numbers

    # Return the sum of all unique numbers
    return sum(numbers)

def main():

    # Read the input from text file
    data = read_input("input.txt")

    # Header for the output
    print(f"  ----- Day 5 of AOC 2026 ----- ")

    # Run the program
    for aoc_part in (star1, star2, star2_optimized):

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