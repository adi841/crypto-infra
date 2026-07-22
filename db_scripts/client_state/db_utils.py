# ANSI escape codes for colors
RED = '\033[91m'
GREEN = '\033[92m'
RESET = '\033[0m'

# Function to print text in red
def print_red(text):
    print(f"{RED}{text}{RESET}")

# Function to print text in green
def print_green(text):
    print(f"{GREEN}{text}{RESET}")


if __name__ == "__main__":    
    # Example usage
    print_red("This will be printed in red!")
    print_green("This will be printed in green!")
