
from pathlib import Path
from time import perf_counter


def read_input(filename):

    # Get the path to the input file
    path = Path(__file__).parent / filename

    # Read the file and split it into lines

    # splitlines
    return path.read_text().splitlines()

    # split
    # return path.read_text().split()

def star1(data):

    return 


def star2(data):

    return 


def main():
    # Read the input from text file
    data = read_input("input.txt")

    # Header for the output
    print(f"  ----- Day # of AOC 2026 ----- ")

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
