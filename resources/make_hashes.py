# This script reads the first 1000 passwords from 'RockyouPasswords01.txt',
# hashes them using SHA-1, and writes the resulting hashes to 'target_hashes.txt

import hashlib
import binascii
import os

def sha1_hash(password):
    # SHA-1 hash is standard and supported by hashlib
    hash_bytes = hashlib.sha1(password.encode('utf-8')).digest()
    return binascii.hexlify(hash_bytes).decode('ascii')

# Paths (relative to PwAudit folder)
input_path = 'datasets/RockyouPasswords01.txt'
output_path = 'datasets/target_hashes.txt'
NUM_HASHES = 1000 

# Ensure the output directory exists
os.makedirs(os.path.dirname(output_path), exist_ok=True)

# Read, hash, and write the first 1000 lines
try:
    with open(input_path, 'r', encoding='utf-8', errors='ignore') as infile, \
    open(output_path, 'w') as outfile:
        
        for i, line in enumerate(infile):
            if i >= NUM_HASHES:
                break
            
            password = line.strip()
            if password:
                # Use the SHA-1 function
                hash_val = sha1_hash(password)
                outfile.write(f"{hash_val}\n")
        
    print(f"Successfully created {NUM_HASHES} SHA-1 hashes in {output_path}")
    print("\n*** IMPORTANT: Hashcat mode for SHA-1 is '-m 100'. ***")

except FileNotFoundError:
    print(f"Error: Input file not found at {input_path}")
    print("Please check the path for Rockyou Passwords 01.txt")