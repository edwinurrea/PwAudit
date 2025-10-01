"""
File: baseline_test.py
Description: Attempts to crack passwords of varying complexity through either bruteForce or dictionary
"""
import csv
import datetime
import itertools
import math
import os
import random
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import yaml
import string

from tqdm import tqdm
from tqdm.contrib.itertools import product

#Global Variables
config_file_path = 'pwaudit_config.yaml'
log_path = 'input/log.csv'
debug_mode = True

def write_to_log(data_object):
    """
    Appends a dictionary as a new row to a CSV file.
    Creates the file and writes headers if it doesn't exist.

    Args:
        log_path (str): The path to the CSV file.
        data_object (dict): The dictionary containing the data for one row.
    """
    # Get the fieldnames from the keys of the dictionary
    fieldnames = data_object.keys()

    # Check if the file already exists to decide whether to write headers
    file_exists = os.path.isfile(log_path)

    # Open the file in append mode ('a') with newline=''
    with open(log_path, 'a', newline='') as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)

        # Write the header only if the file is being created
        if not file_exists:
            writer.writeheader()

        # Write the data from the dictionary
        writer.writerow(data_object)
def load_config(path):
    """
    Loads the configuraiton for the test

    Args:
        path (str): The configuration file path

    Returns:
        config: The config object or None
    """
    try:
        with open(path, 'r') as config:
            config = yaml.safe_load(config)
            return config
    except FileNotFoundError:
        print(f"Error: {config_file_path} file is missing")
        return None
    except yaml.YAMLError as exc:
        print(f"Error parsing YAML file: {exc}")
        return None
def select_random_input(filename):
    """
    Selects a random input from a file

    Args:
        filename (str): The name of the file to read data from. Must be in the input directory

    Returns:
        A random row from the input file
    """
    try:
        with open('input/' + filename, 'r', encoding='utf-8') as file:
            lines = file.readlines()
            if not lines:
                return "Error: File is empty."
            random_row = random.choice(lines)
            return random_row.strip()
    except FileNotFoundError:
        return f"Error: The file '{filename}' was not found."
def read_csv_to_list(filename, column_index=0):
    """Reads a CSV file and returns a list of strings from the given column."""
    result = []
    with open(filename, newline='', encoding='utf-8') as csvfile:
        reader = csv.reader(csvfile)
        for row in reader:
            if len(row) > column_index:   # make sure the column exists
                result.append(row[column_index].strip())
    return result
def set_input(config):
    """
    Sets how the input is collected (manual, auto, dataset)

    Args:
        config (str): The configuration object

    Returns:
        A password to crack
    """
    input_config = config['input']
    input_string=''
    # manual - will ask user for input
    if input_config['mode'] == 'manual':
        input_string = input("Enter the password to crack against ")
    # dataset - will grab a random row from the input file
    if input_config['mode'] == 'dataset':
        input_string = select_random_input(input_config['input_file_name'])
    # auto - will generate the password to crack based on configuration provided
    if input_config['mode'] == 'auto':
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
        input_string = ''.join(random.choice(characters) for _ in range(random_size))
    print(string_complexity(input_string)) #Outputs the string complexity
    return input_string
def run_with_timeout(func, config, timeout_seconds):
    """
    Runs a function with a timeout

    Args:
        func(str): The string of the function to run
        config (str): The configuration object
        timeout_seconds (int): how long seconds the function should run up to
    """
    with ThreadPoolExecutor(max_workers=1) as executor:
        future = executor.submit(func, config)
        try:
            return future.result(timeout=timeout_seconds)
        except TimeoutError:
            executor.shutdown(wait=False, cancel_futures=True)
            raise
def has_dictionary_word(s):
    """
    Determines if the input string has a word from the word dataset

    Args:
        s(str): The input string

    Returns:
        true/false on whether the input string had a word
    """
    wordlist=read_csv_to_list('resources/word_list.csv')
    s_lower = s.lower()
    return any(word in s_lower for word in wordlist)
def string_complexity(s: str):
    """
    Rates the complexity of a string based on length, components, uniqueness of characters, entropy, pool_size, and search space.
    Provides a scoring and rating.
    If it contains a word from the dictionary list it will deduct significantly from the scoring.

    Args:
        s(str): The input string

    Returns:
        true/false on whether the input string had a word
    """
    length = len(s)
    counts = Counter(s)

    # Character categories
    has_lower = any(c.islower() for c in s)
    has_upper = any(c.isupper() for c in s)
    has_digit = any(c.isdigit() for c in s)
    has_special = any(c in string.punctuation for c in s)

    categories = {
        "lowercase": has_lower,
        "uppercase": has_upper,
        "digits": has_digit,
        "specials": has_special,
    }
    category_count = sum(categories.values())

    # Shannon entropy
    probs = [count / length for count in counts.values()] if length else [0]
    entropy = -sum(p * math.log2(p) for p in probs) if length else 0

    # Character pool size based on categories
    pool_size = 0
    if has_lower: pool_size += 26
    if has_upper: pool_size += 26
    if has_digit: pool_size += 10
    if has_special: pool_size += len(string.punctuation)

    # Estimated search space (password possibilities)
    search_space = pool_size ** length if pool_size else 0

    # Rating score
    score = length + (category_count * 5) + int(entropy * 2)
    contains_word = has_dictionary_word(s)

    if contains_word:
        score -= 15
        if score < 0: score = 0
    if score < 15:
        rating = "Weak"
    elif score < 25:
        rating = "Medium"
    elif score < 35:
        rating = "Strong"
    else:
        rating = "Very Strong"

    return {
        "length": length,
        "categories_used": categories,
        "unique_characters": len(set(s)),
        "entropy": entropy,
        "pool_size": pool_size,
        "search_space": search_space,
        "score": score,
        "rating": rating,
        "estimated_max_time_minutes": round((search_space/7000000)/60,2)
    }
# Algorithms --------------------------------
def brute_force(config_data):
    """
    Brute force will try all possible combinations possible.

    Args:
        config_data: The configuration

    Returns:
        true/false if password was cracked.
    """
    test_input = set_input(config_data)
    test_results = (string_complexity(test_input))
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
    if debug_mode: print(f"Using character set: {characters}")
    max_length = alg_config['maximum']
    min_length = alg_config['minimum']
    start_time = datetime.datetime.now()
    total_iterations = sum(len(characters) ** length for length in range(min_length, max_length + 1))
    found = False
    test_results["password"] = test_input
    # Use a single progress bar for the entire search
    with tqdm(total=total_iterations, unit="it", desc="Cracking Password") as pbar:
        for length in range(min_length, max_length + 1):
            for p in itertools.product(characters, repeat=length):
                if ''.join(p) == test_input:
                    # Ensure final messages are printed after the progress bar
                    pbar.close()
                    print(f"\nSuccess! The password was found: {''.join(p)}")
                    # Use a flag to break out of all loops
                    found = True
                    break # Break inner loop

                pbar.update(1)
            if found:
                break # Break outer loop
    if not found:
        print("\nPassword was not found within the specified length range.")
    end_time = datetime.datetime.now()
    duration = end_time - start_time
    print(f"Duration: {duration}")
    test_results["duration"] = duration
    test_results["found"]=found
    write_to_log(test_results)
    return found


def dictionary_attack(config_data):
    """
    Will form a string following a specific combination to attempt to crack the input

    Args:
        config_data: The configuration

    Returns:
        true/false if password was cracked.
    """
    words = read_csv_to_list('resources/word_list.csv')
    years = [str(y) for y in range(1900, 2100)]

    test_input = set_input(config_data)
    dictionary = config_data['algorithm']['dictionary']

    # Ensure dictionary is treated as a list of components
    array = dictionary.split(',')

    start_time = datetime.datetime.now()
    sequences_to_test = []

    for component in array:
        match component.strip():
            case "word":
                sequences_to_test.append(words)
            case "year":
                sequences_to_test.append(years)
            case "word+year":
                combinations = (w + y for w, y in itertools.product(words, years))
                sequences_to_test.append(combinations)
            case _:
                print(f"Warning: Unknown dictionary component '{component}' ignored.")
    for password_candidate in itertools.chain(*sequences_to_test):
        if str(password_candidate) == str(test_input):
            end_time = datetime.datetime.now()
            duration = end_time - start_time
            print(f"Success! The password was found: {password_candidate}")
            print(f"Duration: {duration}")
            return True
    return False
config_data = load_config(config_file_path)
algorithm_config = config_data['algorithm']
test_config = config_data['test']
ALGORITHM_MAP = {
    'bruteForce': brute_force,
    'dictionary': dictionary_attack,
}

attempts = 0
found = 0
timeout = test_config['timeout']

while attempts < test_config['passwords']:
    algo_type = algorithm_config['type']
    target_function = ALGORITHM_MAP.get(algo_type)

    if target_function:
        if timeout == 0:
            print('running without timeout')
            target_function(config_data)
            found += 1
        else:
            print('running with timeout')
            if run_with_timeout(target_function, config_data, timeout):
                found += 1
    attempts += 1
print(f"{found} out of {attempts} were cracked!")