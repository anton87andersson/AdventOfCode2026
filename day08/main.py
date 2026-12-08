from pathlib import Path
from time import perf_counter

def read_input(filename):

    # Get the path to the input file
    path = Path(__file__).parent / filename

    # Read the file and split it into lines
    return path.read_text().splitlines()

def prepare_input(data):

    # Extract the seed
    seed = data[0].split(": ")[1]

    # Extract the password start position
    password_start = int(data[1].split(": ")[1])

    # Extract the password length
    password_length = int(data[2].split(": ")[1])

    return seed, password_start, password_length

def star1(data):

    # Prepare the input parameters
    seed, password_start, password_length = prepare_input(data)

    # Start with the seed
    word = seed

    # Calculate the required string length
    required_length = password_start + password_length - 1

    # Start at step 1
    step = 1

    # Extend the string until it contains the entire password
    while len(word) < required_length:

        # Calculate the start and end indices
        start = step - 1
        end = start + step

        # Copy the selected letters
        letters = word[start:end]

        # Reverse the selected letters
        reversed_letters = letters[::-1]

        # Append the reversed letters
        word += reversed_letters
        # Move to the next step
        step += 1

    # Calculate the password indices
    start = password_start - 1
    end = start + password_length
    print("String length:", len(word))
    print("Completed steps:", step - 1)

    # Calculate the password indices
    start = password_start - 1
    end = start + password_length

    # Extract the password
    password = word[start:end]

    return password

def get_word_length(seed_length, step):

    # Calculate the string length after N steps
    return seed_length + step * (step + 1) // 2

def find_step(seed_length, index):

    # Set the search boundaries
    low = 1
    high = index + 1

    # Find the first step containing the index
    while low <= high:

        # Calculate the middle step
        mid = (low + high) // 2

        # Calculate the string length at this step
        length = get_word_length(seed_length, mid)

        # Search earlier steps if the index exists
        if length > index:
            high = mid - 1

        # Otherwise, search later steps
        else:
            low = mid + 1

    return low

def get_original_index(seed_length, index):

    # Find the step where the letter was added
    step = find_step(seed_length, index)

    # Calculate the string length before this step
    previous_length = get_word_length(seed_length, step - 1)

    # Find the position within the appended block
    offset = index - previous_length

    # Find the last index of the copied block
    last_index = 2 * step - 2

    # Calculate the original index
    original_index = last_index - offset

    return original_index

def get_letter(seed, index):

    # Get the length of the seed
    seed_length = len(seed)

    # Trace the index back to the seed
    while index >= seed_length:

        index = get_original_index(seed_length, index)

    # Return the original letter
    return seed[index]

def star2(data):

    # Prepare the input parameters
    seed, password_start, password_length = prepare_input(data)

    # Apply the new security protocol (the _ is ignored by python but added to be easier to read)
    password_start += 100_000_000_000_000

    # Calculate the password indices
    start = password_start - 1
    end = start + password_length

    # Build the password
    password = ""

    for index in range(start, end):

        # Find the letter at the current index
        letter = get_letter(seed, index)

        # Append the letter to the password
        password += letter

    return password

def main():

    # Read the puzzle input
    data = read_input("input.txt")

    # Print the header
    print("  ----- Day 8 of AOC 2026 ----- ")

    # Run and measure each star separately
    for aoc_part in (star1, star2):

        start = perf_counter()
        result = aoc_part(data)
        elapsed = perf_counter() - start

        print(f"* {aoc_part.__name__}: {result}")
        print(f"Code runtime: {elapsed * 1000:.3f} ms")

if __name__ == "__main__":
    main()