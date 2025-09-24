# Baseline Test
import datetime
import itertools
import random
from concurrent.futures import ThreadPoolExecutor
import yaml
import string

config_file_path = 'pwaudit_config.yaml'
debug_mode = True

def load_config(path):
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

def read_entire_file(filename):
    """
    Reads a file line by line, and returns a single, randomly selected row.
    """
    try:
        with open('input/' + filename, 'r', encoding='utf-8') as file:
            # 1. Read all lines into a list
            lines = file.readlines()

            # 2. Check if the file is empty (excluding a potential header if needed)
            if not lines:
                return "Error: File is empty."

            # 3. Use random.choice() to select one line
            random_row = random.choice(lines)

            # Optional: Use .strip() to remove the trailing newline (\n) character
            return random_row.strip()

    except FileNotFoundError:
        return f"Error: The file '{filename}' was not found."

def set_input(config):
    input_config = config['input']
    if input_config['mode'] == 'manual':
        return input("Enter the password to crack against ")
    if input_config['mode'] == 'dataset':
        return read_entire_file(input_config['input_file_name'])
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
        return ''.join(random.choice(characters) for _ in range(random_size))
    return None

config_data = load_config(config_file_path)

def run_with_timeout(func, config, timeout_seconds):
    with ThreadPoolExecutor(max_workers=1) as executor:
        future = executor.submit(func, config)
        try:
            return future.result(timeout=timeout_seconds)
        except TimeoutError:
            executor.shutdown(wait=False, cancel_futures=True)
            raise
def dictionary_attack(config_data):
        """
        Simulates a password check using dictionary lists defined in config_data.
        """
        words = [
            'time', 'admin', 'person', 'year', 'way', 'day', 'thing',
            'man', 'world', 'life', 'hand', 'part', 'child',
            'eye', 'woman', 'place', 'work', 'week', 'case',
            'point', 'government', 'company', 'number', 'system',
            'business', 'group', 'problem', 'home', 'money',
            'family', 'room', 'area', 'nation', 'story', 'lot', 'password','qwerty'
        ]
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
    if debug_mode: print(f"Using character set: {characters}")
    max_length = alg_config['maximum']
    min_length = alg_config['minimum']
    start_time = datetime.datetime.now()

    for length in range(min_length, max_length + 1):
        for p in itertools.product(characters, repeat=length):
            if ''.join(p) == test_input:
                end_time = datetime.datetime.now()
                duration = end_time - start_time
                print(f"Success! The password was found: {''.join(p)}")
                print(f"Duration: {duration}")
                return True
    print("Password not found within the specified range.")
    return False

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