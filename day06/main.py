
from pathlib import Path
from time import perf_counter
from collections import deque


def read_input(filename):

    # Get the path to the input file
    path = Path(__file__).parent / filename

    # Read the file and split it into lines
    return path.read_text().splitlines()


def build_graph(data):

    # Store each light ID and its connected neighbors
    connections = {}

    for line in data:

        # Separate the light ID from its neighboring light IDs
        light, neighbors = line.split("-")
        light = int(light)
        neighbors = neighbors.split(",")

        # Register the light if it does not already exist
        if light not in connections:
            connections[light] = set()

        for neighbor in neighbors:
            neighbor = int(neighbor)

            # Register the neighboring light if needed
            if neighbor not in connections:
                connections[neighbor] = set()

            # Wires connect lights in both directions
            connections[light].add(neighbor)
            connections[neighbor].add(light)

    return connections


def find_corners(connections):

    # Store the IDs of the four corner lights
    corners = []

    for light, neighbors in connections.items():

        # Corner lights have exactly two connections
        if len(neighbors) == 2:
            corners.append(light)

    return corners


# Breadth-First Search (BFS)
# Calculate the shortest distance from a starting light
# to every other reachable light in the graph
def bfs(connections, start):

    # The starting light has a distance of zero
    distances = {start: 0}

    # Use a FIFO queue to visit lights in distance order
    queue = deque([start])

    # Continue until all reachable lights have been visited
    while queue:

        # Remove the first light from the queue
        light = queue.popleft()

        # Each neighboring light is one additional step away
        next_distance = distances[light] + 1

        for neighbor in connections[light]:

            # Skip lights that have already been visited
            if neighbor in distances:
                continue

            # Store the shortest distance to the neighbor
            distances[neighbor] = next_distance

            # Add the neighbor to the end of the queue
            queue.append(neighbor)

    return distances


def get_corner_distances(connections):

    # Identify the four corners of the square grid
    corners = find_corners(connections)

    # Choose any corner as the local origin (0, 0)
    corner_a = corners[0]
    distances_a = bfs(connections, corner_a)

    # The opposite corner is twice the side length away
    side_length = max(distances_a.values()) // 2

    # Find an adjacent corner to represent (side_length, 0)
    for corner in corners:

        if distances_a[corner] == side_length:
            corner_b = corner
            break

    # Calculate the distances from the second corner
    distances_b = bfs(connections, corner_b)

    return distances_a, distances_b, side_length


def get_position(distance_a, distance_b, side_length):

    # The distances from two adjacent corners are:
    # distance_a = x + y
    # distance_b = side_length - x + y
    #
    # Solve these equations to find the local coordinates
    x = (distance_a - distance_b + side_length) // 2
    y = distance_a - x

    return x, y


def get_orientations(x, y):

    # Return all eight possible orientations of a square grid
    # Four rotations and four reflected orientations
    return [
        (x, y),
        (-y, x),
        (-x, -y),
        (y, -x),
        (-x, y),
        (x, -y),
        (y, x),
        (-y, -x)
    ]


def star1(data):

    # Build the graph of all connected lights
    connections = build_graph(data)

    # Calculate the distances from two adjacent corners
    distances_a, distances_b, side_length = get_corner_distances(
        connections
    )

    # The center is one side length away from both corners
    for light in connections:

        if distances_a[light] == side_length:
            if distances_b[light] == side_length:
                return light


def star2(data):

    # Build the graph of all connected lights
    connections = build_graph(data)

    # Calculate the distances from two adjacent corners
    distances_a, distances_b, side_length = get_corner_distances(
        connections
    )

    # Required coordinates of the three reference lights
    reference_1 = (47, 30)
    reference_2 = (29, 59)
    reference_3 = (56, 35)

    # ID of the light whose coordinates we need to find
    target_light = 2026

    # Store the local coordinates of the required lights
    positions = {}

    # Only calculate positions for the reference and target lights
    for light in [1, 2, 3, target_light]:

        positions[light] = get_position(
            distances_a[light],
            distances_b[light],
            side_length
        )

    # Generate all possible orientations for each required light
    orientations_1 = get_orientations(*positions[1])
    orientations_2 = get_orientations(*positions[2])
    orientations_3 = get_orientations(*positions[3])
    orientations_target = get_orientations(*positions[target_light])

    # Test each orientation until all reference coordinates match
    for i in range(len(orientations_1)):

        # Get the transformed coordinates of the reference lights
        x1, y1 = orientations_1[i]
        x2, y2 = orientations_2[i]
        x3, y3 = orientations_3[i]

        # Calculate the offset needed to position light 1 correctly
        offset_x = reference_1[0] - x1
        offset_y = reference_1[1] - y1

        # Reject the orientation if light 2 is incorrectly positioned
        if (x2 + offset_x, y2 + offset_y) != reference_2:
            continue

        # Reject the orientation if light 3 is incorrectly positioned
        if (x3 + offset_x, y3 + offset_y) != reference_3:
            continue

        # The correct orientation and offset have now been found
        target_x, target_y = orientations_target[i]

        # Apply the same offset to the target light
        target_x += offset_x
        target_y += offset_y

        # Return the coordinates in the required x,y format
        return f"{target_x},{target_y}"


def main():

    # Read the puzzle input
    data = read_input("input.txt")

    # Print the header
    print("  ----- Day 6 of AOC 2026 ----- ")

    # Run and measure each star separately
    for aoc_part in (star1, star2):

        # Start the timer
        start = perf_counter()

        # Execute the solution
        result = aoc_part(data)

        # Calculate the elapsed execution time
        elapsed = perf_counter() - start

        # Print the result and runtime in milliseconds
        print(f"* {aoc_part.__name__}: {result}")
        print(f"Code runtime: {elapsed * 1000:.3f} ms")


if __name__ == "__main__":
    main()
