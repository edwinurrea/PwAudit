# 🔐 PwAudit: Modern Password Cracking Analysis
### AI vs. Probability: A Comparative Study of GNPassGAN and Prob-Hashcat

## 📚 Overview
**PwAudit** is a benchmarking framework designed to evaluate the efficacy of modern password cracking algorithms. We compared traditional baselines against two advanced methods: **GNPassGAN** (a Generative Adversarial Network) and **Prob-Hashcat** (a rule-based probabilistic model).

Our research revealed a critical performance dichotomy: while Generative AI is capable of creating novel passwords, it "overthought" standard security targets. **Prob-Hashcat achieved a 100% success rate** in under 4 seconds, while GNPassGAN struggled with a 0.1% recovery rate on the same dataset, proving that probabilistic mutation remains the superior vector for standard dictionary-derivative passwords.

---

## 📊 Key Findings & Visuals

**Prob-Hashcat** successfully recovered 100% of the targets across the entire entropy spectrum, effectively exploiting human patterns despite high theoretical complexity.

### Performance Comparison

| Algorithm | Type | Success Rate | Time to Crack | Complexity |
| :--- | :--- | :--- | :--- | :--- |
| **Prob-Hashcat** | Probabilistic Rules | **100.0%** | **3.99s** | $O(d \times r)$ |
| **GNPassGAN** | Deep Learning (AI) | 0.1% | N/A* | $O(n)$ (Training: Hours) |
| **Baseline** | Brute Force | Varies | Exp. High | $O(k^n)$ |

*> GNPassGAN performance was limited by dataset alignment issues, prioritizing complex novel passwords over the target set.*

---

## 🛠️ The Algorithms

### 🤖 GNPassGAN (Generative Adversarial Network)
We implemented a pre-trained GAN to generate a custom wordlist of probabilistic password candidates.
* **Method:** Generates a new, custom wordlist based on learned patterns rather than existing dictionaries.
* **Result:** Struggled with simple targets; better suited for "future-proofing" against complex, machine-generated passwords.

### 🎲 Prob-Hashcat (Accelerated Probabilistic Guessing)
A "Dictionary Amplifier" approach utilizing Hashcat's rule engine.
* **Method:** Applies the `best66.rule` set to a base dictionary (RockYou), performing mutations like toggling case, reversing strings, and appending dates.
* **Result:** Highly effective at predicting human behavior.

---

## 💻 Installation & Usage

### Prerequisites
* Python 3.x
* [Hashcat](https://hashcat.net/hashcat/) installed and added to PATH.
* **Note:** If you encounter `OpenCL` errors (Hashcat Issue #3365), ensure you are using absolute paths in your configuration.

### Setup
```bash
# Clone the repository
git clone https://github.com/edwinurrea/PwAudit.git

# Install dependencies
pip install -r requirements.txt
```

### Running the Benchmark
```bash
# Run Baseline evaluations
python baseline_test.py

# Run Prob-Hashcat and GNPassGAN evaluations
python advanced_algorithms.py

# Generate Reports
python make_graphs.py
```

### 👥 The Team

**Kennesaw State University - CS 6045: Advanced Algorithms**

* **Edwin Urrea** - Team Lead 
* **Angela Onwuka** - Documentation 
* **Ashanti Harris** - Evaluations & Metrics 
* **Ethan Hills** - Baselines
* **Dameon Jones** - Dataset & Scalability