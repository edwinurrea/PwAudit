# Baseline Test
import random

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
print(set_input(config_data))

#if config_data:
#    print("Successfully read config file:")
#    print(config_data)
#
#    # Access specific values
#    input = config_data['input']
#    algorithm = config_data['algorithm']
#    print(f"\ninput configuration: {input}")
#    print(f"Algorithm configuration: {algorithm}")