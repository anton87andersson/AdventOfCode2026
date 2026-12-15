from pathlib import Path
from time import perf_counter

def read_input(filename):

    # Get the path to the input file
    path = Path(__file__).parent / filename

    # Read the file and split it into lines
    return path.read_text().splitlines()

def check_condition(acc, condition):

    # Split the condition into its individual parts
    parts = condition.split()

    # Get the comparison operator and threshold
    operator = parts[1]
    threshold = int(parts[2])

    # Check if the condition is satisfied
    if operator == "<":
        return acc < threshold

    if operator == ">":
        return acc > threshold

    raise ValueError("Unknown comparison operator")

def execute_instruction(acc, instruction):

    # Separate the operation from its optional condition
    if " if " in instruction:

        instruction, condition = instruction.split(" if ")

        # Skip the instruction if the condition is false
        if not check_condition(acc, condition):
            return acc

    # Split the instruction into its individual parts
    parts = instruction.split()

    # Handle addition
    if parts[2] == "acc":

        value = int(parts[4])

        return acc + value

    # Handle subtraction
    if parts[4] == "acc":

        value = int(parts[2])

        return value - acc

    raise ValueError("Unknown instruction")

def run_program(data, item_number):

    # Initialize the accumulator with the item number
    acc = item_number

    # Execute each instruction in order
    for instruction in data:

        acc = execute_instruction(acc, instruction)

    # Return the final location ID
    return acc

def star1(data):

    # The item number of the official hard copy of pi
    item_number = 2026

    return run_program(data, item_number)

def reverse_operation(acc, instruction):

    # Split the instruction into its individual parts
    parts = instruction.split()

    # Reverse addition by subtracting the value
    if parts[2] == "acc":

        value = int(parts[4])

        return acc - value

    # Reverse subtraction using the same operation
    if parts[4] == "acc":

        value = int(parts[2])

        return value - acc

    raise ValueError("Unknown instruction")

def reverse_instruction(acc, instruction):

    # Store all possible previous accumulator values
    possible_values = set()

    # Check if the instruction has a condition
    if " if " in instruction:

        instruction, condition = instruction.split(" if ")

        # Calculate the previous value if the operation was executed
        previous_acc = reverse_operation(acc, instruction)

        # The condition must have been true before the operation
        if check_condition(previous_acc, condition):

            possible_values.add(previous_acc)

        # The value remains unchanged if the condition was false
        if not check_condition(acc, condition):

            possible_values.add(acc)

    else:

        # Unconditional instructions must have been executed
        previous_acc = reverse_operation(acc, instruction)

        possible_values.add(previous_acc)

    return possible_values

def reverse_interval(interval, instruction):

    low, high = interval

    # Split the instruction into its individual parts
    parts = instruction.split()

    # Reverse addition
    if parts[2] == "acc":

        value = int(parts[4])

        return (low - value, high - value)

    # Reverse subtraction and swap the boundaries
    if parts[4] == "acc":

        value = int(parts[2])

        return (value - high, value - low)

    raise ValueError("Unknown instruction")


def filter_interval(interval, condition, expected):

    low, high = interval

    # Get the comparison operator and threshold
    parts = condition.split()

    operator = parts[1]
    threshold = int(parts[2])

    # Restrict the interval based on the condition
    if operator == "<":

        if expected:
            high = min(high, threshold - 1)
        else:
            low = max(low, threshold)

    elif operator == ">":

        if expected:
            low = max(low, threshold + 1)
        else:
            high = min(high, threshold)

    else:
        raise ValueError("Unknown comparison operator")

    # Discard empty intervals
    if low > high:
        return None

    return (low, high)


def reverse_instruction(interval, instruction):

    possible_intervals = []

    # Check if the instruction has a condition
    if " if " in instruction:

        instruction, condition = instruction.split(" if ")

        # Reverse the operation
        previous_interval = reverse_interval(
            interval, instruction
        )

        # Keep values where the condition was true
        executed = filter_interval(
            previous_interval, condition, True
        )

        if executed is not None:
            possible_intervals.append(executed)

        # Keep unchanged values where the condition was false
        skipped = filter_interval(
            interval, condition, False
        )

        if skipped is not None:
            possible_intervals.append(skipped)

    else:

        # Unconditional instructions must have been executed
        previous_interval = reverse_interval(
            interval, instruction
        )

        possible_intervals.append(previous_interval)

    return possible_intervals


def merge_intervals(intervals):

    # Return an empty list if no intervals remain
    if not intervals:
        return []

    # Sort intervals by their lower boundary
    intervals.sort()

    merged = [intervals[0]]

    # Merge overlapping and adjacent intervals
    for low, high in intervals[1:]:

        previous_low, previous_high = merged[-1]

        if low <= previous_high + 1:

            merged[-1] = (
                previous_low,
                max(previous_high, high)
            )

        else:

            merged.append((low, high))

    return merged

def star2(data):

    # The item number we want to locate
    item_number = 2026

    # Start with a single-value interval
    intervals = [(item_number, item_number)]

    # Process all instructions in reverse order
    for instruction in reversed(data):

        previous_intervals = []

        # Find all possible intervals before the instruction
        for interval in intervals:

            possible = reverse_instruction(
                interval, instruction
            )

            previous_intervals.extend(possible)

        # Merge overlapping and adjacent intervals
        intervals = merge_intervals(previous_intervals)

    # Count all integers represented by the intervals
    total = 0

    for low, high in intervals:

        total += high - low + 1

    return total

def main():

    data = read_input("input.txt")

    print("  ----- Day 11 of AOC 2026 ----- ")

    # Run and measure each star separately
    for aoc_part in (star1, star2):

        start = perf_counter()
        result = aoc_part(data)
        elapsed = perf_counter() - start

        print(f"* {aoc_part.__name__}: {result}")
        print(f"Code runtime: {elapsed * 1000:.3f} ms")

if __name__ == "__main__":
    main()