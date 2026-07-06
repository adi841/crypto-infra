import random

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

def check_input_num():
    num_ = random.randint(100, 999)
    input_num = input(f"Check the RED text remarks. Enter the number {num_} to continue: ")
    if input_num != str(num_):
        raise ValueError("You entered the wrong number") 