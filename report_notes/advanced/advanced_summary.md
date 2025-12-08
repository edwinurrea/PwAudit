## PWAudit Advanced Algorithms

### Our Advanced Algorithms
For our in-depth analysis, we are evaluating two state-of-the-art password guessing strategies: GNPassGAN (2022) and Prob-Hashcat (2024).

#### GNPassGAN (Generative Adversarial Network): 
This is an AI-driven approach. Instead of using a static wordlist, GNPassGAN uses a machine learning model (a GAN) trained on real, leaked passwords. Its goal is to "learn" the patterns and structures of human-created passwords to generate new, novel guesses that are not present in any existing dictionary. It acts as a "creative guesser."

#### Prob-Hashcat (Probabilistic Rule-Based): 
This is not a new cracking tool, but a highly optimized strategy for use with Hashcat. It uses a probabilistic model to apply the most effective mutation rules (like best66.rule) to a base dictionary (like RockYou). It acts as a "dictionary amplifier," intelligently mutating common passwords to find common variations.

### Our Python Implementation
Our advanced_algorithms.py script serves as an automation and benchmarking framework to run these advanced attacks. It does not re-implement the algorithms themselves but instead uses the subprocess module to control the industry-standard hashcat.exe cracking tool.

The script manages the entire testing pipeline:

#### Configuration: 
It defines absolute paths to all necessary files, including the target hashes, dictionaries, rule files, and output logs.

#### Execution: 
It constructs and runs the specific Hashcat commands for each attack, pointing to either the GNPassGAN-generated list or the RockYou list with Prob-Hashcat rules.

#### Progress Tracking: 
It accurately measures performance by reading the Hashcat "potfile" (cracked_passwords_potfile.txt) before and after each attack to determine exactly how many new passwords were cracked in that phase.

#### Reporting:

##### An Aggregate Report (advanced_aggregate_results.csv): 
Summarizes the high-level performance of each attack (total time, success rate, avg. time per crack).

##### A Detailed Analysis (advanced_password_analysis.csv): 
Performs a deep-dive analysis on every single password in the target list, calculating metrics like length, entropy, character categories, and a strength score, while also flagging which ones were successfully cracked. This allows us to find patterns in why certain passwords failed.

### Why These Algorithms?
We chose these two algorithms to represent the cutting edge of offensive password analysis. While our baselines (brute force, dictionary) show the history of cracking, GNPassGAN and Prob-Hashcat show the present and future.

This comparison will allows us to evaluate two different philosophies:

#### Generative (AI): 
Can an AI generate novel passwords that rule-based systems would miss? This tests the "Coverage" and "Scalability" of AI models.

#### Probabilistic (Rule-Based): 
Can we optimize existing dictionary attacks to be so fast and smart that they remain the most effective tool? This tests the "Computational Efficiency" and "Success Rate" of rule-based attacks.

This comparison directly addresses our project objective to evaluate the limitations of modern algorithms and propose relevant defensive strategies.

### Methodology & Efficiency Analysis

#### Prob-Hashcat is a High-Throughput "Dictionary Amplifier"

The Prob-Hashcat methodology is an optimized rule-based attack. Its time complexity is roughly O(n * r), where n is the size of the base dictionary and r is the number of rules being applied.

#### Observed Efficiency: 
As our first test showed (100% success), this method is devastatingly effective when the target passwords are even tangentially related to the base dictionary. The best66.rule file is a highly optimized set of common mutations (like Password -> Password123!).

#### Limitation: 
This attack's performance is entirely dependent on the quality of its base dictionary and rules. It has no mechanism for "inventing" a password that doesn't share a root with a dictionary word.

#### GNPassGAN is a Two-Phase "Creative Guesser"

The GNPassGAN methodology has two distinct phases:

#### Training (Offline): 
This is the computationally massive, deep learning phase where the GAN model is trained. This takes significant time (hours or days) and GPU resources.

#### Attack (Online): 
This is the phase our script tests. The trained model generates a static wordlist (GNPassGAN_generated.txt), and we use it in a simple dictionary attack. The complexity of the attack itself is linear, O(n), where n is the number of passwords the AI generated.

#### Observed Effectiveness: 
Our initial test (0.1% success) demonstrated that GNPassGAN was not the right tool for this specific job. Our targets were simple variations of RockYou passwords, which Prob-Hashcat is designed to find.

#### Potential Strength: 
GNPassGAN's strength is not in finding simple mutations but in generating completely novel passwords (e.g., Tr@v3L!ngMan) that are not in any dictionary but follow human patterns. Our next test will be to evaluate its performance against a target list of more complex, unique passwords to see if this generative strength provides an advantage.

### Key Files & Artifacts

advanced_algorithms.py: The main Python benchmarking script.

datasets/target_hashes.txt: The list of 1,000 target SHA1 hashes.

datasets/RockyouPasswords01.txt: The base dictionary for the Prob-Hashcat attack.

datasets/GNPassGAN_generated.txt: The AI-generated password list for the GNPassGAN attack.

advanced_algs/cracked_passwords_potfile.txt: Hashcat's log file of all cracked passwords; used to track progress.

advanced_algs/best66.rule: The probabilistic ruleset used by Prob-Hashcat.

advanced_algs/hashcat-7.1.2/hashcat.exe: The core external cracking engine.

advanced_algs/GNPassGAN/: The folder meant to hold the complete source code for the GNPassGAN algorithm itself.