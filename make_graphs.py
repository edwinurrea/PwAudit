import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

# Set the style for academic reports
sns.set(style="whitegrid")

def plot_advanced_results():
  # Define the file path for advanced aggregate results
  file_path = os.path.join("report_notes", "advanced", "advanced_aggregate_results.csv")

  if not os.path.exists(file_path):
    print(f"Skipping Advanced Plot: {file_path} not found. Run advanced_algorithms.py first.")
    return
  
  # Read the CSV file into a DataFrame
  df = pd.read_csv(file_path)

  # 1. Success Rate Comparison (Bar Chart)
  plt.figure(figsize=(8, 5))
  ax = sns.barplot(x="algorithm", y="success_rate", data=df, palette="viridis")
  plt.title("Algorithm Effectiveness: Success Rate Comparison", fontsize=14)
  plt.ylabel("Success Rate (%)")
  plt.xlabel("Algorithm")
  plt.ylim(0, 115) 

  # Add numbers on top of bars
  for i in ax.containers:
    ax.bar_label(i, fmt='%.1f%%', padding=3)
  
  plt.savefig("chart_success_rate.png", dpi=300)
  print("Generated chart_success_rate.png")

def plot_password_analysis():
  # Load the detailed password analysis
  file_path = os.path.join("report_notes", "advanced", "advanced_password_analysis.csv")

  if not os.path.exists(file_path):
    print(f"Skipping Analysis Plot: {file_path} not found.")
    return
  
  df = pd.read_csv(file_path)

  # 2. Entropy Distribution (Histogram)
  plt.figure(figsize=(10, 6))

  sns.histplot(data=df, x="entropy", kde=True, color="green", bins=20)

  plt.title("Entropy Distribution of Successfully Cracked Passwords", fontsize=14)
  plt.xlabel("Shannon Entropy (bits)")
  plt.ylabel("Number of Passwords")

  plt.savefig("chart_entropy_analysis.png", dpi=300)
  print("Generated fixed chart_entropy_analysis.png")

def plot_baseline_theoretical():
  # 3. Baseline Time Complexity (Line Chart)
  # Since baseline takes forever to run, we plotted the data points in the report notes manually.
  data = {
    "Charset": ["Digits (0-9)", "Lowercase (a-z)", "Lower+Upper", "Full ASCII"],
    "Search Space":[10**6, 26**6, 52**6, 95**6],
    "Time (Minutes)": [0.001, 0.92, 59.04, 1863.71]  # Hypothetical times
  }
  df = pd.DataFrame(data)

  plt.figure(figsize=(10, 6))
  ax = sns.barplot(x="Charset", y="Time (Minutes)", data=df, palette="magma")
  
  plt.yscale("log") # Log scale for better visualization/exponential growth
  plt.title("Brute Force: Time Complexity by Character Set (Length=6)", fontsize=14)
  plt.ylabel("Max Time to Crack (Minutes) - Log Scale")
  
  for i in ax.containers:
    ax.bar_label(i, fmt='%.2f', padding=3)
    
  plt.savefig("chart_baseline_complexity.png", dpi=300)
  print("Generated chart_baseline_complexity.png")

if __name__ == "__main__":
  plot_advanced_results()
  plot_password_analysis()
  plot_baseline_theoretical()