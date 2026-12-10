from pathlib import Path
from time import perf_counter
from collections import deque
from math import prod
from heapq import heappush, heappop


DIRECTIONS = [
    (0, -1),  # Up
    (0, 1),   # Down
    (-1, 0),  # Left
    (1, 0)    # Right
]

def read_input(filename):

    # Get the path to the input file
    path = Path(__file__).parent / filename

    # Read the file and split it into lines
    return path.read_text().splitlines()


def prepare_regions(data):

    regions = []
    region = []

    # Separate the regions using blank lines
    for line in data:

        if not line.strip():

            if region:
                regions.append(region)
                region = []

        else:
            region.append(line)

    # Add the final region
    if region:
        regions.append(region)

    return regions


def find_robots(region):

    robots = []

    # Find the starting position of each robot
    for y, row in enumerate(region):

        for x, tile in enumerate(row):

            if tile == "@":
                robots.append((x, y))

    return robots


def find_shortest_path(region, start):

    height = len(region)
    width = len(region[0])

    # Store positions and their distance from the start
    queue = deque([(start, 0)])

    # Keep track of visited positions
    visited = {start}

    shelters = []

    # Search the reachable area using BFS
    while queue:

        position, distance = queue.popleft()
        x, y = position

        # Check if a shelter has been reached
        if region[y][x] == "S":
            shelters.append((position, distance))

        # Verify that robots are isolated from each other
        if position != start and region[y][x] == "@":
            raise ValueError("Robots share the same area")

        # Check all four movement directions
        for dx, dy in DIRECTIONS:

            neighbor_x = x + dx
            neighbor_y = y + dy

            # Skip positions outside the region
            if not (0 <= neighbor_x < width and
                    0 <= neighbor_y < height):
                continue

            # Robots cannot move onto crystals
            if region[neighbor_y][neighbor_x] == "#":
                continue

            neighbor = (neighbor_x, neighbor_y)

            # Skip already visited positions
            if neighbor in visited:
                continue

            # Mark the position as visited
            visited.add(neighbor)

            # Add the position with its new distance
            queue.append((neighbor, distance + 1))

    # Each isolated robot must have exactly one shelter
    if len(shelters) != 1:
        raise ValueError("Expected exactly one reachable shelter")

    # Return the distance to the shelter
    return shelters[0][1]


def calculate_region_instructions(region):

    # Find all robots in the region
    robots = find_robots(region)

    total_instructions = 0

    # Calculate the shortest path for each robot
    for robot in robots:

        instructions = find_shortest_path(region, robot)

        # Add the robot's instructions to the region total
        total_instructions += instructions

    return total_instructions

def star1(data):

    # Separate the input into individual regions
    regions = prepare_regions(data)

    region_results = []

    # Calculate the minimum instructions for each region
    for index, region in enumerate(regions, start=1):

        instructions = calculate_region_instructions(region)

        region_results.append(instructions)

        # Temporary debug information
        print(f"Region {index}: {instructions} instructions")

    # Multiply the results from all regions
    return prod(region_results)


def find_shelters(region):

    shelters = []

    # Find the position of each shelter
    for y, row in enumerate(region):

        for x, tile in enumerate(row):

            if tile == "S":
                shelters.append((x, y))

    return shelters


def move_robot(region, position, direction):

    x, y = position
    dx, dy = direction

    # Calculate the new position
    new_x = x + dx
    new_y = y + dy

    # Stay in place if the new position is outside the region
    if not (0 <= new_y < len(region) and
            0 <= new_x < len(region[new_y])):
        return position

    # Stay in place if a crystal blocks the movement
    if region[new_y][new_x] == "#":
        return position

    return (new_x, new_y)


def get_shelter_distances(region, shelter):

    # Start BFS from the shelter
    queue = deque([shelter])

    # Store the shortest distance from each position
    distances = {shelter: 0}

    while queue:

        position = queue.popleft()

        # Calculate the distance to neighboring positions
        next_distance = distances[position] + 1

        # Check all four movement directions
        for direction in DIRECTIONS:

            neighbor = move_robot(region, position, direction)

            # Skip already visited positions
            if neighbor in distances:
                continue

            # Store the shortest distance
            distances[neighbor] = next_distance

            queue.append(neighbor)

    return distances


def prepare_robot_distances(region, robots):

    shelters = find_shelters(region)

    # Calculate distance maps for all shelters
    shelter_distances = []

    for shelter in shelters:

        distances = get_shelter_distances(region, shelter)

        shelter_distances.append(distances)

    robot_distances = []

    # Find the distance map belonging to each robot
    for robot in robots:

        reachable_shelters = []

        for distances in shelter_distances:

            if robot in distances:
                reachable_shelters.append(distances)

        # Each robot must have exactly one reachable shelter
        if len(reachable_shelters) != 1:
            raise ValueError("Expected one reachable shelter")

        distances = reachable_shelters[0]

        # Verify that no other robot shares this area
        for other_robot in robots:

            if other_robot != robot and other_robot in distances:
                raise ValueError("Robots share the same area")

        robot_distances.append(distances)

    return robot_distances


def broadcast_instruction(region, state, direction):

    new_positions = []

    # Send the same instruction to every robot
    for position in state:

        new_position = move_robot(region, position, direction)

        new_positions.append(new_position)

    # Return the combined state of all robots
    return tuple(new_positions)


def estimate_remaining(state, robot_distances):

    remaining = 0

    # Find the largest individual distance to a shelter
    for index, position in enumerate(state):

        distance = robot_distances[index][position]

        if distance > remaining:
            remaining = distance

    return remaining


def find_minimum_broadcast(region):

    # Find the starting positions of all robots
    robots = find_robots(region)

    start_state = tuple(robots)

    # Precalculate distances to the shelters
    robot_distances = prepare_robot_distances(region, robots)

    # Calculate the initial estimated cost
    estimate = estimate_remaining(start_state, robot_distances)

    # Store states in a priority queue
    queue = []

    heappush(queue, (estimate, 0, start_state))

    # Store the lowest instruction count for each state
    best_cost = {start_state: 0}

    # Count the number of explored states
    explored_states = 0

    # Search for the optimal instruction sequence using A*
    while queue:

        priority, instructions, state = heappop(queue)

        # Skip states that have already been reached faster
        if instructions != best_cost[state]:
            continue

        explored_states += 1

        # Check if all robots are in their shelters
        if estimate_remaining(state, robot_distances) == 0:

            return instructions

        # Try broadcasting each possible instruction
        for direction in DIRECTIONS:

            new_state = broadcast_instruction(
                region, state, direction
            )

            # Skip instructions that move no robots
            if new_state == state:
                continue

            # Each broadcast costs one instruction
            new_cost = instructions + 1

            # Skip states already reached with fewer instructions
            if new_state in best_cost:

                if best_cost[new_state] <= new_cost:
                    continue

            # Store the improved instruction count
            best_cost[new_state] = new_cost

            # Estimate the remaining instructions
            estimate = estimate_remaining(
                new_state, robot_distances
            )

            # Calculate the total estimated cost
            priority = new_cost + estimate

            # Add the new state to the priority queue
            heappush(
                queue, (priority, new_cost, new_state)
            )

    raise ValueError("No broadcast solution found")


def star2(data):

    # Separate the input into individual regions
    regions = prepare_regions(data)

    region_results = []

    # Find the minimum broadcast instructions for each region
    for index, region in enumerate(regions, start=1):

        instructions = find_minimum_broadcast(region)

        region_results.append(instructions)

    # Multiply the results from all regions
    return prod(region_results)


def main():

    data = read_input("input.txt")

    print("  ----- Day 10 of AOC 2026 ----- ")

    # Run and measure each star separately
    for aoc_part in (star1,star2):

        start = perf_counter()
        result = aoc_part(data)
        elapsed = perf_counter() - start

        print(f"* {aoc_part.__name__}: {result}")
        print(f"Code runtime: {elapsed * 1000:.3f} ms")


if __name__ == "__main__":
    main()
