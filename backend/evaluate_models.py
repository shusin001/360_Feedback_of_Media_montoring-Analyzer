import matplotlib.pyplot as plt
import numpy as np
import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification
from datasets import load_dataset
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import MultinomialNB
from sklearn.metrics import accuracy_score, precision_recall_fscore_support

# --- 1. Load Your DistilBERT Model (Copied from app.py) ---
print("🔹 Loading NLP sentiment model...")
tokenizer = AutoTokenizer.from_pretrained("distilbert-base-uncased-finetuned-sst-2-english")
model = AutoModelForSequenceClassification.from_pretrained("distilbert-base-uncased-finetuned-sst-2-english")
# We use the model's own labels map, but sst2 uses 0/1 labels.
# Model's map: {0: 'negative', 1: 'positive'}
# SST-2 map:   {0: 'negative', 1: 'positive'}
# They match perfectly.
labels_map = {0: "negative", 1: "positive"}

def nlp_sentiment(text):
    """Gets sentiment for a single piece of text."""
    try:
        inputs = tokenizer(text, return_tensors="pt", truncation=True, max_length=512)
        with torch.no_grad():
            outputs = model(**inputs)
        scores = outputs.logits[0].detach().numpy()
        scores = np.exp(scores) / np.exp(scores).sum()
        max_index = scores.argmax()
        return labels_map[max_index]
    except Exception as e:
        print(f"Error in NLP sentiment: {e}")
        return "negative" # Return a default on error

# --- 2. Load SST-2 Dataset ---
print("🔹 Loading SST-2 dataset...")
dataset = load_dataset("sst2")

# Use a smaller subset for faster training/evaluation if needed
# For the final paper, use the full sets.
# train_data = dataset['train'].shuffle(seed=42).select(range(5000))
# test_data = dataset['validation'].shuffle(seed=42).select(range(400))

train_data = dataset['train']
test_data = dataset['validation']

# Prepare data
X_train = [item['sentence'] for item in train_data]
y_train = [labels_map[item['label']] for item in train_data]

X_test = [item['sentence'] for item in test_data]
y_test_true = [labels_map[item['label']] for item in test_data]

print(f"Loaded {len(X_train)} training samples and {len(X_test)} test samples.")

# --- 3. Train Baseline Models ---
print("🔹 Training baseline models...")
# Create TF-IDF features
vectorizer = TfidfVectorizer(max_features=5000)
X_train_tfidf = vectorizer.fit_transform(X_train)
X_test_tfidf = vectorizer.transform(X_test)

# Train Logistic Regression
lr_model = LogisticRegression(max_iter=1000)
lr_model.fit(X_train_tfidf, y_train)
print("Logistic Regression trained.")

# Train Naive Bayes
nb_model = MultinomialNB()
nb_model.fit(X_train_tfidf, y_train)
print("Naive Bayes trained.")

# --- 4. Get Predictions from All Models ---
print("🔹 Getting predictions...")
# Baseline predictions
y_pred_lr = lr_model.predict(X_test_tfidf)
y_pred_nb = nb_model.predict(X_test_tfidf)

# DistilBERT predictions (this will take a moment)
y_pred_distilbert = [nlp_sentiment(text) for text in X_test]
print("DistilBERT predictions complete.")

# --- 5. Calculate Metrics ---
def calculate_metrics(y_true, y_pred):
    """Calculates metrics for a model."""
    # Ensure 'positive' is the positive label for precision/recall/f1
    precision, recall, f1, _ = precision_recall_fscore_support(
        y_true, y_pred, average='binary', pos_label='positive'
    )
    accuracy = accuracy_score(y_true, y_pred)
    return {
        "Accuracy": accuracy,
        "Precision": precision,
        "Recall": recall,
        "F1-Score": f1
    }

metrics_lr = calculate_metrics(y_test_true, y_pred_lr)
metrics_nb = calculate_metrics(y_test_true, y_pred_nb)
metrics_distilbert = calculate_metrics(y_test_true, y_pred_distilbert)

print("Metrics (LR):", metrics_lr)
print("Metrics (NB):", metrics_nb)
print("Metrics (DistilBERT):", metrics_distilbert)

# --- 6. Plot the Graph (Mimics Reference Paper) ---
print("🔹 Plotting graph...")
labels = ['Logistic Regression', 'Naive Bayes', 'DistilBERT (Ours)']
metrics_to_plot = ['Accuracy', 'Precision', 'Recall', 'F1-Score']
data = {
    'Accuracy': [metrics_lr['Accuracy'], metrics_nb['Accuracy'], metrics_distilbert['Accuracy']],
    'Precision': [metrics_lr['Precision'], metrics_nb['Precision'], metrics_distilbert['Precision']],
    'Recall': [metrics_lr['Recall'], metrics_nb['Recall'], metrics_distilbert['Recall']],
    'F1-Score': [metrics_lr['F1-Score'], metrics_nb['F1-Score'], metrics_distilbert['F1-Score']],
}

x = np.arange(len(labels))  # the label locations
width = 0.2  # the width of the bars
multiplier = 0

fig, ax = plt.subplots(figsize=(10, 6))

colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728'] # Blue, Orange, Green, Red

for i, (metric, values) in enumerate(data.items()):
    offset = width * multiplier
    rects = ax.bar(x + offset, [v * 100 for v in values], width, label=metric, color=colors[i])
    ax.bar_label(rects, padding=3, fmt='%.1f')
    multiplier += 1

# Add some text for labels, title and axes ticks
ax.set_ylabel('Percentage (%)')
ax.set_title('Performance Comparison of Sentiment Classification Models')
ax.set_xticks(x + width * 1.5, labels)
ax.legend(loc='upper left', ncols=4)
ax.set_ylim(0, 110) # Set Y-axis limit to 110 to make room for labels

plt.tight_layout()
plt.savefig('model_comparison.png')
print("✅ Graph saved as 'model_comparison.png'!")