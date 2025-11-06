import matplotlib.pyplot as plt
import numpy as np

print("🔹 Plotting system latency graph...")

# Data from your paper 
# Using averages: Crawling (17.5s), Sentiment (1s), DB (0.05s), Alert (3s)
components = ['Crawling Speed (avg)', 'Sentiment Inference (avg)', 'Database Insertion', 'Alert Latency (avg)']
times = [17.5, 1.0, 0.05, 3.0]

plt.figure(figsize=(8, 5))
bars = plt.bar(components, times, color=['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728'])

# Add labels on top of the bars
plt.bar_label(bars, fmt='%.2fs')

plt.ylabel('Time (seconds)')
plt.title('Average Latency per System Component')
plt.xticks(rotation=15, ha='right') # Slightly rotate for readability
plt.tight_layout()
plt.savefig('system_latency.png')

print("✅ Graph saved as 'system_latency.png'!")