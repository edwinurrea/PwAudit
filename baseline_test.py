# Baseline Test
import datetime
import itertools
import random
from concurrent.futures import ThreadPoolExecutor

import yaml
import string
#Load the Config file

config_file_path = 'pwaudit_config.yaml'
debug_mode = False

def load_config(path):
    try:
        with open(path, 'r') as config:
            config = yaml.safe_load(config)
            return config
    except FileNotFoundError:
        print(f"Error: baselineConfig.yaml file is missing")
        return None
    except yaml.YAMLError as exc:
        print(f"Error parsing YAML file: {exc}")
        return None


def set_input(config):
    input_config = config['input']
    if(input_config['manual']):
        return 0
    else:
        characters = ""
        minimum = input_config['minimum']
        maximum = input_config['maximum']
        random_size = random.randint(minimum, maximum)
        if debug_mode: print(random_size)
        if input_config['lowercase']:
            characters += string.ascii_lowercase
        if input_config['uppercase']:
            characters += string.ascii_uppercase
        if input_config['numbers']:
            characters += string.digits
        if input_config['specials']:
            characters += string.punctuation
        if debug_mode: print(characters)
        return ''.join(random.choice(characters) for _ in range(random_size))

# Read the configuration from the file
config_data = load_config(config_file_path)

input_array = set_input(config_data)

# A helper function to run your algorithm with a timeout
def run_with_timeout(func, config, timeout_seconds):
    with ThreadPoolExecutor(max_workers=1) as executor:
        future = executor.submit(func, config)
        try:
            return future.result(timeout=timeout_seconds)
        except TimeoutError:
            executor.shutdown(wait=False, cancel_futures=True)
            raise

def brute_force(config_data):
    test_input = set_input(config_data)
    print(f"The password to crack is: {test_input}")
    alg_config = config_data['algorithm']
    characters = ''
    if alg_config['lowercase']:
        characters += string.ascii_lowercase
    if alg_config['uppercase']:
        characters += string.ascii_uppercase
    if alg_config['numbers']:
        characters += string.digits
    if alg_config['specials']:
        characters += string.punctuation
    print(f"Using character set: {characters}")
    max_length = alg_config['maximum']
    min_length = alg_config['minimum']
    # Start the timer
    start_time = datetime.datetime.now()

    # Loop through possible lengths
    for length in range(min_length, max_length + 1):
        # Use itertools to generate all possible combinations
        for p in itertools.product(characters, repeat=length):
            # Join the tuple of characters into a string for comparison
            if ''.join(p) == test_input:
                end_time = datetime.datetime.now()
                duration = end_time - start_time
                print(f"Success! The password was found: {''.join(p)}")
                print(f"Duration: {duration}")
                # Exit all loops once a match is found
                return True

    # This code will only be reached if the password is not found
    print("Password not found within the specified range.")
    return False

algorithm_config = config_data['algorithm']
test_config = config_data['test']
attempts = 0
found = 0
timeout = test_config['timeout']
while attempts < test_config['passwords']:
    if algorithm_config['type'] == 'bruteForce':
        if run_with_timeout(brute_force, config_data, timeout):
            found += 1
    attempts += 1


print(f"{found} out of {attempts} were cracked!")

#if config_data:
#    print("Successfully read config file:")
#    print(config_data)
#
#    # Access specific values
#    input = config_data['input']
#    algorithm = config_data['algorithm']
#    print(f"\ninput configuration: {input}")
#    print(f"Algorithm configuration: {algorithm}")