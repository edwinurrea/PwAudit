# PwAudit 🔑
An Analysis of Modern Password-Cracking Algorithms.

PwAudit is a research project that evaluates and compares password cracking algorithms, focusing on effectiveness, efficiency, and scalability.  
Developed by Team 5 for Advanced Algorithms, CS6045, Fall 2025.

---

## 🚀 Project Overview
Password security remains one of the most critical issues in cybersecurity.  
Attackers use various cracking strategies (brute force, dictionary, probabilistic models, and deep learning approaches like GNPassGAN).  
Our project benchmarks these approaches to understand their trade-offs and provide defense recommendations.  

---

## 🎯 Objectives
- Implement brute force and dictionary-based password cracking algorithms as baselines.  
- Compare GNPassGAN and Prob-Hashcat in depth.  
- Evaluate algorithms on success rate, average crack time, efficiency, coverage, and scalability.  
- Propose defense strategies (e.g., password policies, hashing practices) based on findings.  

---

## ⚙️ Tech Stack
- **Language**: Python 3.10+
- **Libraries/Tools**: NumPy, Hashlib, PyTorch, Matplotlib/Seaborn  
- **Datasets**: RockYou (subset), HaveIBeenPwned (public lists), synthetic datasets  

---

## 📂 Repo Structure
- `algorithms/` → Implementations of cracking algorithms  
- `experiments/` → Scripts for running benchmarks and scalability tests  
- `evaluation/` → Metrics, analysis tools, and plots  
- `docs/` → Reports and notes  
- `demo/` → Demo-ready notebook for Oct 26 presentation  

---

## 📊 Performance Metrics
- **Success Rate** – % of passwords guessed  
- **Avg. Time to Crack** – Mean cracking time per guess  
- **Computational Efficiency** – CPU/GPU & memory usage  
- **Coverage** – Diversity of cracked passwords (short/long, simple/complex)  
- **Scalability** – Performance as dataset size and password length increase  

---

## 🛡️ Backup Plan
If GNPassGAN proves too computationally heavy, we will:  
1. Use lightweight probabilistic models (Prob-Hashcat, SE#PCFG).  
2. Limit dataset size/complexity to smaller experiments.  
3. Utilize free cloud compute (Colab/AWS) for constrained GNPassGAN runs.  

---

## 📅 Timeline
- **Week 1–2**: Implement brute force + dictionary baselines  
- **Week 3**: Dataset prep + scalability framework  
- **Week 4**: Implement GNPassGAN/Prob-Hashcat + initial results  
- **Week 5**: Evaluation metrics + plots  
- **Oct 26**: Demo-ready notebook + defense strategies  

---

## 👥 Team 5 Members
- Ethan Hills – Algorithm Baselines Lead  
- Edwin Urrea – Advanced Algorithm Lead  
- Dameon Jones – Dataset & Scalability Lead  
- Ashanti Harris – Evaluation & Metrics Lead  
- Angie Onwuka – Documentation & Demo Lead  

---

## 📜 License
This project is for academic purposes only. Not intended for real-world password cracking or malicious use.
