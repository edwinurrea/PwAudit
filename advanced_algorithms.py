import subprocess
import os
import time
import re
import csv
import sys
import math
import string
from typing import Dict, List, Generator

from tqdm import tqdm

# --- CONFIGURATION ---# Get the absolute path to the directory containing this script (PwAudit/PwAudit)
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__)) 

HASH_FILE = os.path.join(PROJECT_ROOT, "datasets", "target_hashes.txt") 
GNPASSGAN_REPO_DIR = os.path.join(PROJECT_ROOT, "advanced_algs", "GNPassGAN")
PROB_HASHCAT_RULES = os.path.join(PROJECT_ROOT, "advanced_algs", "best66.rule")
TEST_WORDLIST = os.path.join(PROJECT_ROOT, "datasets", "RockyouPasswords01.txt") 
GNPASSGAN_OUTPUT = os.path.join(PROJECT_ROOT, "datasets", "GNPassGAN_generated.txt")

REPORT_DIR = os.path.join(PROJECT_ROOT, "report_notes", "advanced")
AGGREGATED_RESULTS_CSV = os.path.join(REPORT_DIR, "advanced_aggregate_results.csv")
PASSWORD_ANALYSIS_CSV = os.path.join(REPORT_DIR, "advanced_password_analysis.csv")

HASHCAT_MODE = 100 # SHA1 hash mode. Adjust as needed.

HASHCAT_EXECUTABLE = os.path.join(PROJECT_ROOT, "advanced_algs", "hashcat-7.1.2", "hashcat.exe")

CRACKED_PASSWORDS_FILE = os.path.join(PROJECT_ROOT, "advanced_algs", "cracked_passwords_potfile.txt")

# --- UTILITY FUNCTIONS ---
def run_command(command: List[str]) -> Generator[str, None, None]:
    """Runs a command as a subprocess and yields its output line by line."""
    try:
        executable_path = command[0]
        executable_dir = os.path.dirname(executable_path)

        process = subprocess.Popen(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            stdin=subprocess.DEVNULL,
            text=True,
            encoding='utf-8',
            errors='replace',
            cwd=executable_dir
        )

        try:
            for line in iter(process.stdout.readline, ''):
                yield line.strip()
        finally:
            process.stdout.close()

        return_code = process.wait()
        if return_code not in [0, 1]:
            tqdm.write(f"Command failed with return code {return_code}.")

    except FileNotFoundError:
        print(f"Error: Executable not found. Check if Hashcat/Python scripts are in PATH.")
        yield "ERROR: FILE NOT FOUND"
    except Exception as e:
        print(f"An error occurred while executing command: {e}")
        yield "ERROR: UNEXPECTED"

def count_potfile_entries(potfile_path: str) -> int:
    """Counts the number of entries in a Hashcat potfile."""
    if not os.path.exists(potfile_path):
        return 0
    with open(potfile_path, 'r', encoding='utf-8', errors='ignore') as f:
        return len(f.readlines())

def execute_hashcat_attack(hashcat_cmd: List[str], total_hashes: int, attack_name: str) -> Dict:
    """Executes a Hashcat attack and tracks progress."""
    start_time = time.time()

    previously_cracked_count = count_potfile_entries(CRACKED_PASSWORDS_FILE)

    remaining_hashes = total_hashes - previously_cracked_count
    if remaining_hashes < 0:
        remaining_hashes = 0
    
    print(f"\n--- Starting Attack: ({attack_name}) ---")
    print(f"{previously_cracked_count} hashes were already cracked in previous sessions. Targeting remaining: {remaining_hashes}")

    hashcat_cmd.extend(["--status", "--status-timer", "1"])

    recovered_regex = re.compile(r"Recovered\.*\s*:\s*(\d+)/(\d+)")
    
    with tqdm(total=total_hashes, desc=f"Cracking ({attack_name})", unit="hashes") as pbar:
        pbar.update(previously_cracked_count)

        for line in run_command(hashcat_cmd):
            if line.startswith("ERROR"):
                tqdm.write(f"An error occurred during the {attack_name} attack. Exiting.")
                break

            progress_match = recovered_regex.search(line)
            if progress_match:
                cracked_in_session = int(progress_match.group(1))
                pbar.update((previously_cracked_count + cracked_in_session) - pbar.n)

        end_time = time.time()
        total_time = end_time - start_time

        final_cracked_count = count_potfile_entries(CRACKED_PASSWORDS_FILE)

        cracked_this_run = final_cracked_count - previously_cracked_count

        print(f"\n\nAttack '{attack_name}' completed in {total_time:.2f} seconds.")
        print(f"Cracked {cracked_this_run} new passwords (Total: {final_cracked_count}/{total_hashes}).")

    return {
        "cracked_now": cracked_this_run,
        "previously_cracked": previously_cracked_count,
        "total_time_s": total_time,
    }

# --- ADVANCED ALGORITHM FUNCTIONS ---
def gnpassgan_sample_and_crack(total_hashes: int) -> Dict:
    """Generates passwords using trained GNPassGAN model and cracks hashes."""
    
    print("\n--- Phase 1: GNPassGAN Dictionary Attack ---")
    print(f"Targeting '{os.path.basename(HASH_FILE)}' with pre-generated wordlist '{os.path.basename(GNPASSGAN_OUTPUT)}'.")
    time.sleep(1)
    
    hashcat_cmd = [
        HASHCAT_EXECUTABLE, "-m", str(HASHCAT_MODE), # SHA1 mode
        "-a", "0", # Attack mode 0: Straight (Dictionary)
        "--force", # Bypass warnings for demo purposes
        "--quiet", # Suppress non-essential output
        HASH_FILE, # Target hash file
        GNPASSGAN_OUTPUT, # Generated password list
        "--potfile-path", CRACKED_PASSWORDS_FILE # Specify potfile to log cracked passwords
    ]
    
    return execute_hashcat_attack(hashcat_cmd, total_hashes, "GNPassGAN")

def probhashcat_crack(total_hashes: int) -> Dict:
    """Runs a Hashcat rule-based attack using Prob-Hashcat rules."""
    print("\n--- Phase 2: Prob-Hashcat Rule-Based Attack ---")
    print(f"Applying the '{os.path.basename(PROB_HASHCAT_RULES)}' ruleset to '{os.path.basename(TEST_WORDLIST)}'.")
    # Run Hashcat in Rule-based attack mode on a base dictionary/wordlist

    hashcat_cmd = [
        HASHCAT_EXECUTABLE, "-m", str(HASHCAT_MODE), # SHA1 mode
        "-a", "0", # Attack mode 0: Straight (Dictionary)
        "-r", PROB_HASHCAT_RULES, # Apply the custom rules
        "--force", # Bypass warnings for demo purposes
        "--quiet", # Suppress non-essential output
        HASH_FILE, # Target hash file
        TEST_WORDLIST, # Base wordlist
        "--potfile-path", CRACKED_PASSWORDS_FILE # Specify potfile to log cracked passwords
    ]

    return execute_hashcat_attack(hashcat_cmd, total_hashes, "Prob-Hashcat")

def calculate_entropy(password: str) -> float:
    """Calculates the Shannon entropy of a password."""
    if not password:
        return 0.0

    char_counts = {}
    for char in password:
        char_counts[char] = char_counts.get(char, 0) + 1

    entropy = 0.0
    pw_length = len(password)
    for count in char_counts.values():
        probability = count / pw_length
        entropy -= probability * math.log2(probability)

    return entropy

def get_password_stats(password:str) -> Dict:
    """Returns statistics about the password."""
    length = len(password)
    if length == 0:
        return {
            "length": 0,
            "categories_used": 0,
            "unique_characters": 0,
            "entropy": 0.0,
            "score": 0,
            "rating": "Very Weak"
        }

    # Character category checks
    categories = set()
    has_lower = any(c in string.ascii_lowercase for c in password)
    has_upper = any(c in string.ascii_uppercase for c in password)
    has_digits = any(c in string.digits for c in password)
    has_symbols = any(c in string.punctuation for c in password)

    # Add categories used
    if has_lower: categories.add("lowercase")
    if has_upper: categories.add("uppercase")
    if has_digits: categories.add("digits")
    if has_symbols: categories.add("symbols")

    categories_used = len(categories)
    unique_characters = len(set(password))
    entropy = calculate_entropy(password)

    # Simple scoring system
    score = 0
    score += length * 2.5
    score += categories_used * 6
    score += int(entropy * 1.5)
    score += (unique_characters / length) * 5
    
    # Determine rating
    rating = "Very Weak"
    if score > 60:
        rating = "Very Strong"
    elif score > 45:
        rating = "Strong"
    elif score > 30:
        rating = "Medium"
    elif score > 15:
        rating = "Weak"

    return {
        "length": length,
        "categories_used": categories_used,
        "unique_characters": unique_characters,
        "entropy": round(entropy, 2),
        "score": int(score),
        "rating": rating
    }

def generate_password_analysis_report(target_hash_file: str, potfile_path: str, output_csv_path: str):
    """
    Generates a detailed CSV report analyzing every password (cracked or not)
    from the target hash file.
    """
    print("\n" + "="*40)
    print("--- Generating Detailed Password Analysis ---")
    print("="*40)

    # 1. Read the potfile to see what was cracked
    cracked_passwords = {} # {hash: password}
    if os.path.exists(potfile_path):
        with open(potfile_path, 'r', encoding='utf-8', errors='ignore') as f:
            for line in f:
                line = line.strip()
                if ':' in line:
                    try:
                        # Handle potential extra colons in the password
                        parts = line.split(':', 1)
                        hash_val = parts[0]
                        password = parts[1]
                        cracked_passwords[hash_val] = password
                    except Exception as e:
                        print(f"Warning: Could not parse potfile line: {line} - {e}")

    # 2. Read all target hashes
    all_target_hashes = []
    try:
        with open(target_hash_file, 'r') as f:
            all_target_hashes = [line.strip() for line in f if line.strip()]
    except FileNotFoundError:
        print(f"Error: Target hash file not found at {target_hash_file}")
        return

    # 3. Write the detailed analysis CSV
    fieldnames = [
        "hash", "password", "found", "length", "categories_used", 
        "unique_characters", "entropy", "score", "rating"
    ]
    
    with open(output_csv_path, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        
        for hash_val in all_target_hashes:
            row = {}
            if hash_val in cracked_passwords:
                password = cracked_passwords[hash_val]
                stats = get_password_stats(password)
                row = {
                    "hash": hash_val,
                    "password": password,
                    "found": True,
                    **stats
                }
            else:
                # For passwords not found
                row = {
                    "hash": hash_val,
                    "password": "N/A (Not Cracked)",
                    "found": False,
                    "length": "N/A",
                    "categories_used": "N/A",
                    "unique_characters": "N/A",
                    "entropy": "N/A",
                    "score": "N/A",
                    "rating": "N/A"
                }
            writer.writerow(row)
            
    print(f"Detailed password analysis saved to {os.path.basename(output_csv_path)}")

# --- MAIN EXECUTION ---
if __name__ == "__main__":
    # Handle reset flag (do --reset to clear previous cracked passwords/potfile)
    if "--reset" in sys.argv:
        if os.path.exists(CRACKED_PASSWORDS_FILE):
            print(f"Resetting cracked passwords file: {os.path.basename(CRACKED_PASSWORDS_FILE)}")
            os.remove(CRACKED_PASSWORDS_FILE)
        else:
            print("No cracked passwords file to reset.")
        print("-"*40)

    # Ensure directories exist
    os.makedirs(os.path.dirname(AGGREGATED_RESULTS_CSV), exist_ok=True)
    
    # Count total hashes to crack
    try:
        with open(HASH_FILE, 'r') as f:
            total_hashes = len(f.readlines())
        print(f"Total unique hashes to crack: {total_hashes}")
    except FileNotFoundError:
        print(f"Error: Hash file {HASH_FILE} not found. Exiting.")
        sys.exit(1)

    all_results = []

    # 1. GNPassGAN Evaluation
    gnpass_results = gnpassgan_sample_and_crack(total_hashes=total_hashes)
    gnpass_results["algorithm"] = "GNPassGAN"
    all_results.append(gnpass_results)

    # 2. Prob-Hashcat Evaluation
    prob_results = probhashcat_crack(total_hashes=total_hashes)
    prob_results["algorithm"] = "Prob-Hashcat"
    all_results.append(prob_results)

    # --- AGGREGATE AND REPORT RESULTS ---    
    print("\n" + "="*40)
    print("--- FINAL SUMMARY ---")
    print("="*40)
    
    with open(AGGREGATED_RESULTS_CSV, 'w', newline='') as f:
        fieldnames = ["algorithm", "cracked_now", "previously_cracked", "total_time_s", "success_rate", "avg_time_per_crack_s"]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        
        for results in all_results:
            cracked_now = results["cracked_now"]
            previously_cracked = results["previously_cracked"]
            total_time = results["total_time_s"]
            total_cracked = cracked_now + previously_cracked
            
            success_rate = (total_cracked / total_hashes) * 100 if total_hashes > 0 else 0.0
            avg_time = (total_time / cracked_now) if cracked_now > 0 else 0.0

            metrics = {
                "algorithm": results["algorithm"],
                "cracked_now": results["cracked_now"],
                "previously_cracked": results["previously_cracked"],
                "total_time_s": results["total_time_s"],
                "success_rate": success_rate,
                "avg_time_per_crack_s": avg_time
            }

            writer.writerow(metrics)

            print(f"Algorithm: {metrics['algorithm']}")
            print(f"  Cracked this run: {metrics['cracked_now']}")
            print(f"  Total Cracked:    {total_cracked} / {total_hashes} ({metrics['success_rate']:.2f}%)")
            print(f"  Total Time:       {metrics['total_time_s']:.2f} seconds")
            if metrics['avg_time_per_crack_s'] > 0:
                print(f"  Avg Time per Crack: {metrics['avg_time_per_crack_s']:.4f} seconds\n")

    print(f"\nAggregate results saved to {os.path.basename(AGGREGATED_RESULTS_CSV)}.")
    print(f"Cracked passwords (potfile) saved in: {CRACKED_PASSWORDS_FILE}")

    # --- DETAILED PASSWORD ANALYSIS REPORT ---
    generate_password_analysis_report(
        target_hash_file=HASH_FILE,
        potfile_path=CRACKED_PASSWORDS_FILE,
        output_csv_path=PASSWORD_ANALYSIS_CSV
    )