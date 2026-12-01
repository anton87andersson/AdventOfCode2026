
from pathlib import Path
from time import perf_counter
from collections import Counter
from math import prod



def read_input(filename):
    # Get the filename
    path = Path(__file__).parent / filename
    
    return path.read_text().strip().splitlines()


def star1(data):
    # First we count how many times a number appears in list
    num_of_times_id_appears = Counter(map(int, data))

    # We take the 3 most common numbers, and multiplie them
    result = prod(int(value) for value, _ in num_of_times_id_appears.most_common(3))

    return result


def star2(data):
    # First we count how many times a number appears in list
    num_of_times_id_appears = Counter(map(int, data))

    # We take the 3 least common numbers, and multiplie them
    result = prod([int(value) for value, _ in num_of_times_id_appears.most_common()[:-4:-1]])

    return result


def main():
    # Read the input from text file
    data = read_input("input.txt")

    # Header for the output
    print(f"  ----- Day 1 of AOC 2026 ----- ")

    # Run the program
    for aoc_part in (star1, star2):
        
        # Start the counter
        start = perf_counter()

        # Get the result from the functions for each star
        result = aoc_part(data.copy())

        # Stop counter, and save the result for time
        elapsed = perf_counter() - start

        # Print out the result
        print(f"* {aoc_part.__name__}: {result}")
        print(f"Code runtime: {elapsed * 1000:.3f} ms")


if __name__ == "__main__":
    main()
