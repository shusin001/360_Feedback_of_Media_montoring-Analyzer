import argparse
import json
import smtplib
from datetime import datetime, timezone
from email.mime.text import MIMEText

from pdf2image import convert_from_path
import pytesseract
from transformers import AutoTokenizer, AutoModelForSequenceClassification
import numpy as np
import torch
import os
from flask import Flask, request, jsonify
from werkzeug.utils import secure_filename
from flask_cors import CORS

# Load environment variables from .env file
# NOTE: This file assumes you have a .env file with SENDER_EMAIL and SENDER_PASSWORD
# load_dotenv()

# --- Initialize Flask app ---
app = Flask(__name__)
# Configure CORS to accept requests from the frontend's address
CORS(app, resources={r"/api/*": {"origins": ["http://127.0.0.1:8080", "http://localhost:5173"]}})

# --- NLP Sentiment Model ---
print("🔹 Loading NLP sentiment model for PDF analysis...")
tokenizer = AutoTokenizer.from_pretrained("distilbert-base-uncased-finetuned-sst-2-english")
model = AutoModelForSequenceClassification.from_pretrained("distilbert-base-uncased-finetuned-sst-2-english")
labels_map = {0: "negative", 1: "positive"}

def nlp_sentiment(text):
    inputs = tokenizer(text, return_tensors="pt", truncation=True, max_length=512)
    with torch.no_grad():
        outputs = model(**inputs)
    scores = outputs.logits[0].detach().numpy()
    scores = np.exp(scores) / np.exp(scores).sum()
    max_index = scores.argmax()
    return {"label": labels_map[max_index], "score": float(scores[max_index])}

# --- Department Tagging ---
DEPARTMENT_KEYWORDS = {
    "Finance": ["finance", "budget", "tax", "economy"],
    "Health": ["health", "hospital", "medical", "covid", "vaccine"],
    "Education": ["education", "school", "college", "university"],
    "Defense": ["defense", "army", "military", "security"],
    "Agriculture": ["agriculture", "farm", "crop", "farmer"],
    "Environment": ["environment", "climate", "pollution", "wildlife"],
    "Technology": ["technology", "software", "internet", "ai"],
    "Transport": ["transport", "rail", "road", "aviation"]
}

def department_tags(text):
    tags = []
    text_lower = text.lower()
    for dept, keywords in DEPARTMENT_KEYWORDS.items():
        if any(keyword in text_lower for keyword in keywords):
            tags.append(dept)
    if not tags:
        tags.append("General")
    return tags

@app.route('/api/analyze-pdf', methods=['POST'])
def analyze_pdf_endpoint():
    if 'pdfFile' not in request.files:
        return jsonify({"error": "No PDF file part in the request"}), 400

    file = request.files['pdfFile']
    if file.filename == '':
        return jsonify({"error": "No selected file"}), 400

    if file:
        filename = secure_filename(file.filename)

        # ✅ Save path you provided
        upload_folder = r"C:\Users\sshub\OneDrive\Desktop\Saved_files"
        os.makedirs(upload_folder, exist_ok=True)  # Ensure the directory exists

        filepath = os.path.join(upload_folder, filename)
        file.save(filepath)

        try:
            pages = convert_from_path(filepath)
            full_text = ""
            for page in pages:
                full_text += pytesseract.image_to_string(page, lang="eng") + "\n"

            # ❗ If you want to keep the uploaded file, do NOT delete it
            # os.remove(filepath)

            if not full_text.strip():
                return jsonify({"error": "No text found in PDF"}), 400

            tonality = nlp_sentiment(full_text)
            depts = department_tags(full_text)

            return jsonify({
                "tonality": tonality["label"],
                "tonality_score": tonality["score"],
                "department_tags": depts
            })

        except Exception as e:
            import traceback
            print("Error:", e)
            print("Stack Trace:", traceback.format_exc())
            return jsonify({"error": "Failed to process PDF"}), 500




if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5002)
