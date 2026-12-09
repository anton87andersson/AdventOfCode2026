from pathlib import Path
from time import perf_counter


# -------------------- CONSTANTS --------------------

CONNECTIONS = {
    "|": {"N", "S"},
    "-": {"W", "E"},
    "F": {"S", "E"},
    "7": {"S", "W"},
    "L": {"N", "E"},
    "J": {"N", "W"}
}

DIRECTIONS = {
    "N": (0, -1),
    "E": (1, 0),
    "S": (0, 1),
    "W": (-1, 0)
}

OPPOSITE = {
    "N": "S",
    "E": "W",
    "S": "N",
    "W": "E"
}

PRINT_TIMES = {
    "|": 2,
    "-": 3,
    "F": 5,
    "7": 7,
    "L": 11,
    "J": 13
}


# -------------------- INPUT --------------------

def read_input(filename):
    path = Path(__file__).parent / filename
    return path.read_text().splitlines()


# -------------------- GRID HELPERS --------------------

def prepare_grid(data):
    # Convert the input into a mutable grid
    return [list(line) for line in data]


def get_possible_traces(grid, x, y):
    height = len(grid)
    width = len(grid[0])

    # Store required and forbidden connections
    required = set()
    forbidden = set()

    # Check all four neighboring tiles
    for direction, (dx, dy) in DIRECTIONS.items():

        neighbor_x = x + dx
        neighbor_y = y + dy

        # Connections outside the grid are forbidden
        if not (0 <= neighbor_x < width and
                0 <= neighbor_y < height):
            forbidden.add(direction)
            continue

        neighbor = grid[neighbor_y][neighbor_x]

        # Connections to obstructions are forbidden
        if neighbor == "#":
            forbidden.add(direction)
            continue

        # Damaged traces have unknown connections
        if neighbor == ".":
            continue

        # Check if the neighbor connects to the current tile
        if OPPOSITE[direction] in CONNECTIONS[neighbor]:
            required.add(direction)
        else:
            forbidden.add(direction)

    possible_traces = []

    # Find shapes that satisfy all local constraints
    for trace, connections in CONNECTIONS.items():

        if not required.issubset(connections):
            continue

        if not forbidden.isdisjoint(connections):
            continue

        possible_traces.append(trace)

    return possible_traces


def repair_grid(grid):
    repaired = 0

    # Check all damaged traces
    for y, row in enumerate(grid):
        for x, tile in enumerate(row):

            if tile != ".":
                continue

            possible_traces = get_possible_traces(grid, x, y)

            # Repair the tile if only one shape is possible
            if len(possible_traces) == 1:
                grid[y][x] = possible_traces[0]
                repaired += 1

    return repaired


def repair_local_traces(grid):
    # Repeat until no more local repairs are possible
    while True:
        repaired = repair_grid(grid)

        if repaired == 0:
            break


def calculate_print_time(grid):
    total = 0

    for y, row in enumerate(grid):
        for x, tile in enumerate(row):

            # Skip obstructions and damaged traces
            if tile not in PRINT_TIMES:
                continue

            # Calculate the print time based on shape and position
            base_time = PRINT_TIMES[tile]
            position_factor = 1 + y + 1000 * x

            total += base_time * position_factor

    return total


# -------------------- STAR 1 --------------------

def star1(data):
    grid = prepare_grid(data)

    # Repair all traces that can be determined locally
    repair_local_traces(grid)

    return calculate_print_time(grid)


# -------------------- UNION-FIND --------------------

def initialize_union_find(grid):
    parent = {}
    size = {}

    for y, row in enumerate(grid):
        for x, tile in enumerate(row):

            if tile == "#":
                continue

            # Each trace starts in its own group
            position = (x, y)
            parent[position] = position
            size[position] = 1

    return parent, size


def find(parent, position):
    # Find the root using path compression
    while parent[position] != position:
        parent[position] = parent[parent[position]]
        position = parent[position]

    return position


def union(parent, size, a, b):
    root_a = find(parent, a)
    root_b = find(parent, b)

    # The tiles already belong to the same group
    if root_a == root_b:
        return False

    # Always merge the smaller group into the larger group
    if size[root_a] < size[root_b]:
        root_a, root_b = root_b, root_a

    parent[root_b] = root_a
    size[root_a] += size[root_b]

    return True


# -------------------- CIRCUIT HELPERS --------------------

def get_trace_neighbors(position, trace):
    x, y = position

    # Get the neighboring positions connected by the trace
    for direction in CONNECTIONS[trace]:
        dx, dy = DIRECTIONS[direction]

        yield (x + dx, y + dy)


def connect_trace(parent, size, edges, position, trace):

    for neighbor in get_trace_neighbors(position, trace):

        if neighbor not in parent:
            raise ValueError("Invalid trace connection")

        # Sort the positions to avoid duplicate connections
        edge = tuple(sorted((position, neighbor)))

        if edge in edges:
            continue

        # Register the connection and merge the groups
        edges.add(edge)
        merged = union(parent, size, position, neighbor)

        # A closed loop must contain every trace tile
        if not merged:
            root = find(parent, position)

            if size[root] != len(parent):
                raise ValueError("Premature closed loop")


def connect_known_traces(grid, parent, size):
    edges = set()

    # Register all connections from known trace shapes
    for y, row in enumerate(grid):
        for x, tile in enumerate(row):

            if tile not in CONNECTIONS:
                continue

            connect_trace(parent, size, edges, (x, y), tile)

    return edges


def creates_premature_loop(parent, size, edges, position, trace):
    root = find(parent, position)

    # Track the groups that would be connected by this shape
    connected_roots = {root}
    connected_size = size[root]

    for neighbor in get_trace_neighbors(position, trace):

        edge = tuple(sorted((position, neighbor)))

        # Existing connections do not create new loops
        if edge in edges:
            continue

        neighbor_root = find(parent, neighbor)

        # Check if the new connection would close a loop
        if neighbor_root in connected_roots:

            # Only allow a loop containing all trace tiles
            if connected_size != len(parent):
                return True

        else:
            connected_roots.add(neighbor_root)
            connected_size += size[neighbor_root]

    return False


def repair_connected_grid(grid, parent, size, edges):
    repaired = 0

    for y, row in enumerate(grid):
        for x, tile in enumerate(row):

            if tile != ".":
                continue

            position = (x, y)

            # Find shapes that satisfy the local constraints
            possible_traces = get_possible_traces(grid, x, y)
            valid_traces = []

            # Exclude shapes that create premature loops
            for trace in possible_traces:

                if creates_premature_loop(
                    parent, size, edges, position, trace
                ):
                    continue

                valid_traces.append(trace)

            if not valid_traces:
                raise ValueError("No valid trace shape")

            # Repair the tile if only one valid shape remains
            if len(valid_traces) == 1:
                trace = valid_traces[0]
                grid[y][x] = trace

                # Update the circuit immediately
                connect_trace(parent, size, edges, position, trace)

                repaired += 1

    return repaired


def validate_circuit(grid, parent, edges):

    # Verify that all damaged traces have been repaired
    for row in grid:
        if "." in row:
            raise ValueError("Incomplete repair")

    # Verify that all traces have reciprocal connections
    for y, row in enumerate(grid):
        for x, tile in enumerate(row):

            if tile == "#":
                continue

            for direction in CONNECTIONS[tile]:
                dx, dy = DIRECTIONS[direction]
                neighbor = (x + dx, y + dy)

                if neighbor not in parent:
                    raise ValueError("Invalid trace connection")

                neighbor_x, neighbor_y = neighbor
                neighbor_tile = grid[neighbor_y][neighbor_x]

                if OPPOSITE[direction] not in CONNECTIONS[neighbor_tile]:
                    raise ValueError("Non-reciprocal connection")

    # Verify that all traces belong to one connected group
    roots = set()

    for position in parent:
        roots.add(find(parent, position))

    if len(roots) != 1:
        raise ValueError("Multiple connected groups")

    # A complete circuit has one edge per trace tile
    if len(edges) != len(parent):
        raise ValueError("Incomplete circuit")


# -------------------- STAR 2 --------------------

def star2(data):
    grid = prepare_grid(data)

    # Apply the local repair rules from star 1
    repair_local_traces(grid)

    # Initialize the connected groups
    parent, size = initialize_union_find(grid)
    edges = connect_known_traces(grid, parent, size)

    # Repair the remaining traces without creating smaller loops
    while True:
        repaired = repair_connected_grid(grid, parent, size, edges)

        if repaired == 0:
            break

    # Verify that the result is one complete circuit
    validate_circuit(grid, parent, edges)

    return calculate_print_time(grid)


# -------------------- MAIN --------------------

def main():
    data = read_input("input.txt")

    print("  ----- Day 9 of AOC 2026 ----- ")

    # Run and measure each star separately
    for aoc_part in (star1, star2):

        start = perf_counter()
        result = aoc_part(data)
        elapsed = perf_counter() - start

        print(f"* {aoc_part.__name__}: {result}")
        print(f"Code runtime: {elapsed * 1000:.3f} ms")


if __name__ == "__main__":
    main()
