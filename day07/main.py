from pathlib import Path
from time import perf_counter
from fractions import Fraction


def read_input(filename):

    # Get the path to the input file
    path = Path(__file__).parent / filename

    # Read the file and split it into lines
    return path.read_text().splitlines()


def get_known_positions(data):

    # Store all locations with absolute coordinates
    positions = {}

    # Loop through all instructions
    for line in data:

        if " is at " in line:

            location, coordinates = line.split(" is at ")
            x, y = coordinates.split(",")

            positions[location] = (int(x), int(y))

    return positions


def get_relative_positions(data, positions):

    # Process relative position instructions
    for line in data:

        if " from " in line:

            # Separate the location, offset and reference
            location, instruction = line.split(" is ")
            offset, reference = instruction.split(" from ")

            dx, dy = offset.split(",")
            dx = int(dx)
            dy = int(dy)

            # Skip locations that are already known
            if location in positions:
                continue

            # Calculate the position from a known reference
            if reference in positions:

                x, y = positions[reference]
                positions[location] = (x + dx, y + dy)

    return positions


def get_midpoint_positions(data, positions):

    # Process midpoint instructions
    for line in data:

        if " is between " in line:

            # Separate the location and its references
            location, references = line.split(" is between ")
            reference_a, reference_b = references.split(" and ")

            # Skip locations that are already known
            if location in positions:
                continue

            # Calculate the midpoint between two known positions
            if reference_a in positions and reference_b in positions:

                x1, y1 = positions[reference_a]
                x2, y2 = positions[reference_b]

                positions[location] = (
                    (x1 + x2) / 2,
                    (y1 + y2) / 2
                )

    return positions


def prepare_instructions(data):

    # Store absolute positions
    positions = {}

    # Store relative and midpoint instructions
    relative_instructions = []
    midpoint_instructions = []

    # Parse all instructions once
    for line in data:

        # Absolute position
        if " is at " in line:

            location, coordinates = line.split(" is at ")
            x, y = coordinates.split(",")

            positions[location] = (int(x), int(y))

        # Relative position
        elif " from " in line:

            location, instruction = line.split(" is ")
            offset, reference = instruction.split(" from ")
            dx, dy = offset.split(",")

            relative_instructions.append(
                (location, reference, int(dx), int(dy))
            )

        # Midpoint position
        elif " is between " in line:

            location, references = line.split(" is between ")
            reference_a, reference_b = references.split(" and ")

            midpoint_instructions.append(
                (location, reference_a, reference_b)
            )

    return positions, relative_instructions, midpoint_instructions


# -------------------- STAR 1 --------------------


def star1(data):

    # Get all locations with absolute coordinates
    positions = get_known_positions(data)

    # Count the number of iterations
    number_of_iterations = 0

    # Continue until the shovel is found
    while "SHOVEL" not in positions:

        # Store the number of known positions
        previous_count = len(positions)

        # Calculate new relative and midpoint positions
        positions = get_relative_positions(data, positions)
        positions = get_midpoint_positions(data, positions)

        # Increment the iteration counter
        number_of_iterations += 1

        # Print the current progress
        print(
            f"Known positions: {len(positions)} "
            f"after {number_of_iterations} iteration(s)"
        )

        # Stop if no new positions were found
        if len(positions) == previous_count:
            return None

    # Return the coordinates of the shovel
    x, y = positions["SHOVEL"]

    return f"{int(x)},{int(y)}"


# It's all about speed!
# Remove debug output to reduce execution time.


def star1_optimized(data):

    # Get all locations with absolute coordinates
    positions = get_known_positions(data)

    # Continue until the shovel is found
    while "SHOVEL" not in positions:

        # Store the number of known positions
        previous_count = len(positions)

        # Calculate new relative and midpoint positions
        positions = get_relative_positions(data, positions)
        positions = get_midpoint_positions(data, positions)

        # Stop if no new positions were found
        if len(positions) == previous_count:
            return None

    # Return the coordinates of the shovel
    x, y = positions["SHOVEL"]

    return f"{int(x)},{int(y)}"


# OPTIMIZATION TIME #
#
# Parse all instructions once instead of repeatedly
# parsing them during each iteration.
#
# * star1:              2.023 ms
# * star1_optimized:    1.530 ms
# * star1_optimized_v2: 0.549 ms
#
# 3.68x as fast, with a 72.86% reduction in runtime!


def star1_optimized_v2(data):

    # Prepare all instructions before searching
    positions, relative_instructions, midpoint_instructions = (
        prepare_instructions(data)
    )

    # Continue until the shovel is found
    while "SHOVEL" not in positions:

        # Store the number of known positions
        previous_count = len(positions)

        # Calculate relative positions
        for location, reference, dx, dy in relative_instructions:

            # Skip locations that are already known
            if location in positions:
                continue

            # Calculate the position from a known reference
            if reference in positions:

                x, y = positions[reference]
                positions[location] = (x + dx, y + dy)

        # Calculate midpoint positions
        for location, reference_a, reference_b in midpoint_instructions:

            # Skip locations that are already known
            if location in positions:
                continue

            # Calculate the midpoint between two known positions
            if reference_a in positions and reference_b in positions:

                x1, y1 = positions[reference_a]
                x2, y2 = positions[reference_b]

                positions[location] = (
                    (x1 + x2) / 2,
                    (y1 + y2) / 2
                )

        # Stop if no new positions were found
        if len(positions) == previous_count:
            return None

    # Return the coordinates of the shovel
    x, y = positions["SHOVEL"]

    return f"{int(x)},{int(y)}"


# -------------------- STAR 2 HELPERS --------------------


def get_location_indices(
    positions,
    relative_instructions,
    midpoint_instructions
):

    # Store all unique location names
    locations = set(positions)

    # Add locations from relative instructions
    for location, reference, dx, dy in relative_instructions:

        locations.add(location)
        locations.add(reference)

    # Add locations from midpoint instructions
    for location, reference_a, reference_b in midpoint_instructions:

        locations.add(location)
        locations.add(reference_a)
        locations.add(reference_b)

    # Assign a column index to each location
    location_indices = {}

    for index, location in enumerate(sorted(locations)):

        location_indices[location] = index

    return location_indices


def create_equation(terms, x, y, location_indices):

    # Store only non-zero coefficients
    row = {}

    # Convert location names to column indices
    for location, coefficient in terms:

        index = location_indices[location]

        # Combine coefficients for repeated locations
        row[index] = row.get(index, 0) + Fraction(coefficient)

        # Remove zero coefficients
        if row[index] == 0:
            del row[index]

    # Use fractions to avoid rounding errors
    return row, Fraction(x), Fraction(y)


def build_equations(
    positions,
    relative_instructions,
    midpoint_instructions,
    location_indices
):

    # Store all equations
    equations = []

    # Absolute position: A = (x, y)
    for location, (x, y) in positions.items():

        terms = [(location, 1)]

        equations.append(
            create_equation(terms, x, y, location_indices)
        )

    # Relative position: A - B = (dx, dy)
    for location, reference, dx, dy in relative_instructions:

        terms = [
            (location, 1),
            (reference, -1)
        ]

        equations.append(
            create_equation(terms, dx, dy, location_indices)
        )

    # Midpoint position: 2A - B - C = (0, 0)
    for location, reference_a, reference_b in midpoint_instructions:

        terms = [
            (location, 2),
            (reference_a, -1),
            (reference_b, -1)
        ]

        equations.append(
            create_equation(terms, 0, 0, location_indices)
        )

    return equations


def subtract_equation(
    row,
    x,
    y,
    pivot_row,
    pivot_x,
    pivot_y,
    factor
):

    # Subtract the scaled pivot coefficients
    for index, value in pivot_row.items():

        row[index] = row.get(index, 0) - factor * value

        # Remove zero coefficients to keep the matrix sparse
        if row[index] == 0:
            del row[index]

    # Apply the same operation to both coordinates
    x -= factor * pivot_x
    y -= factor * pivot_y

    return row, x, y


def eliminate_equations(equations):

    # Store equations by their pivot column
    pivots = {}

    # Solve the system using Gauss-Jordan elimination
    for row, x, y in equations:

        # Copy the row to preserve the original equation
        row = row.copy()

        # Eliminate variables using existing pivots
        for pivot_index, (pivot_row, pivot_x, pivot_y) in pivots.items():

            if pivot_index not in row:
                continue

            factor = row[pivot_index]

            row, x, y = subtract_equation(
                row, x, y,
                pivot_row, pivot_x, pivot_y,
                factor
            )

        # Check for empty or inconsistent equations
        if not row:

            if x != 0 or y != 0:
                raise ValueError("Inconsistent equations")

            continue

        # Select the first remaining variable as the pivot
        pivot_index = min(row)
        pivot_value = row[pivot_index]

        # Normalize the pivot coefficient to 1
        for index in row:
            row[index] /= pivot_value

        # Normalize both coordinate values
        x /= pivot_value
        y /= pivot_value

        # Eliminate the new pivot from previous equations
        for old_index, (old_row, old_x, old_y) in pivots.items():

            if pivot_index not in old_row:
                continue

            factor = old_row[pivot_index]

            pivots[old_index] = subtract_equation(
                old_row, old_x, old_y,
                row, x, y,
                factor
            )

        # Store the new pivot equation
        pivots[pivot_index] = (row, x, y)

    return pivots


# -------------------- STAR 2 --------------------
#
# The location of X cannot be found using simple
# forward and backward position calculations.
#
# Instead, convert all instructions into a system
# of linear equations and solve it using
# Gauss-Jordan elimination.
#
# Use a sparse matrix to avoid storing zero coefficients
# and Fraction to avoid floating-point rounding errors.


def star2(data):

    # Prepare all instructions
    positions, relative_instructions, midpoint_instructions = (
        prepare_instructions(data)
    )

    # Assign a column index to each location
    location_indices = get_location_indices(
        positions,
        relative_instructions,
        midpoint_instructions
    )

    # Build the sparse equation system
    equations = build_equations(
        positions,
        relative_instructions,
        midpoint_instructions,
        location_indices
    )

    # Solve the equation system
    pivots = eliminate_equations(equations)

    # Get the column index of X
    target_index = location_indices["X"]

    # Check if X has a unique solution
    if target_index in pivots:

        row, x, y = pivots[target_index]

        # A single coefficient means the position is known
        if len(row) == 1:
            return f"{x},{y}"

    return None


# -------------------- MAIN --------------------


def main():

    # Read the puzzle input
    data = read_input("input.txt")

    # Print the header
    print("  ----- Day 7 of AOC 2026 ----- ")

    # Run and measure each solution separately
    for aoc_part in (
        star1,
        star1_optimized,
        star1_optimized_v2,
        star2
    ):

        start = perf_counter()
        result = aoc_part(data)
        elapsed = perf_counter() - start

        print(f"* {aoc_part.__name__}: {result}")
        print(f"Code runtime: {elapsed * 1000:.3f} ms")


if __name__ == "__main__":
    main()