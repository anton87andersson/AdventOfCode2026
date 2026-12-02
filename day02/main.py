
from pathlib import Path
from time import perf_counter
from collections import Counter



# Stuff to know for this

# The order of the colored waypoint is:
# r o y g b v 

color_waypoint = ["r","o","y","g","b","v"]

def read_input(filename):
    # Get the filename
    path = Path(__file__).parent / filename
    return path.read_text().strip()


def count_steps(current_position, target_color):

    # Take the length of the color_waypoint list
    waypoint_list_length = len(color_waypoint)

    # Move directly forward if the target is ahead
    target_position = color_waypoint.index(target_color)

    # Move directly forward if the target is ahead
    if target_position > current_position:
        distance = target_position - current_position
    else:
        # Wrap around the waypoint list, including a full
        # lap when the target is the current position
        distance = (waypoint_list_length - current_position) + target_position

    # Return the distance and the robot's new position
    return distance, target_position

def star1(data):
    # We need to know where to start
    current_position = 0

    # Total stepts that have been taken
    total_steps = 0

    # we calculate the distance with our function count_steps
    for color in data:
        distance, current_position = count_steps(current_position, color)
        total_steps += distance
    return  total_steps



def star2(data):

    # Get how many times a color appear
    num_of_times_color_appears = Counter(data)

    # The priority order
    priority_order = ["r", "v", "b", "g", "y", "o"]

    # The length of the waypoint list
    waypoint_list_length = len(color_waypoint)

    # Start at position 0
    current_position = 0

    # Count the steps
    total_steps = 0

    for color in priority_order:

        # Take a color from the list of how many times a color appears
        count = num_of_times_color_appears[color]

        # if there is for example 0 reds or 0 blue, we just contiune to the next color
        if count == 0:
            continue

        # Move to the next available color
        distance, current_position = count_steps(current_position, color)

        # Add the distance traveled to reach the color
        total_steps += distance

        # The first instruction has already been consumed.
        # Each remaining instruction requires a full lap.
        total_steps += (count - 1) * waypoint_list_length

    return total_steps


def main():
    # Read the input from text file
    data = read_input("input.txt")

    # Header for the output
    print(f"  ----- Day 2 of AOC 2026 ----- ")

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


if __name__ == "__main__":
    main()
