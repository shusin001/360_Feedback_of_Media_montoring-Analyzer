import requests
from bs4 import BeautifulSoup
from datetime import datetime, timezone
import feedparser
from transformers import AutoTokenizer, AutoModelForSequenceClassification
import torch
import numpy as np
import smtplib
from email.mime.text import MIMEText

from flask import Flask, request, jsonify
from pymongo.mongo_client import MongoClient
from pymongo.server_api import ServerApi
from dotenv import load_dotenv
from werkzeug.security import generate_password_hash, check_password_hash
from bson.objectid import ObjectId
import os
import certifi
from flask_cors import CORS

# Load environment variables
load_dotenv()

# Flask app
app = Flask(__name__)
CORS(app, resources={r"/api/*": {"origins": ["http://127.0.0.1:8080", "http://localhost:5173"]}})

# MongoDB
MONGO_URI = os.getenv("MONGO_URI")
SENDER_EMAIL = os.getenv("SENDER_EMAIL")
SENDER_PASSWORD = os.getenv("SENDER_PASSWORD")
NEWSDATA_API_KEY = os.getenv("NEWSDATA_API_KEY")

if not MONGO_URI:
    raise Exception("MONGO_URI not set")

try:
    client = MongoClient(MONGO_URI, server_api=ServerApi('1'), tlsCAFile=certifi.where())
    db = client.get_database("news_crawler_app")
    users_collection = db.get_collection("users")
    articles_collection = db.get_collection("articles")
    client.admin.command('ping')
    print("✅ Connected to MongoDB Atlas!")
except Exception as e:
    print(f"Error connecting to MongoDB: {e}")
    exit(1)

# Sentiment Analysis
print("🔹 Loading NLP sentiment model...")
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

# Department tagging
DEPARTMENT_KEYWORDS = {
    "Finance": ["finance", "budget", "tax", "revenue", "expenditure", "economy", "fiscal"],
    "Health": ["health", "hospital", "medical", "disease", "covid", "vaccine", "clinic"],
    "Education": ["education", "school", "college", "university", "teacher", "curriculum"],
    "Defense": ["defense", "army", "navy", "air force", "military", "border", "security"],
    "Agriculture": ["agriculture", "farm", "crop", "farmer", "harvest", "fertilizer"],
    "Environment": ["environment", "pollution", "climate", "forest", "wildlife", "eco"],
    "Technology": ["technology", "it", "software", "internet", "ai", "robot", "digital"],
    "Transport": ["transport", "rail", "road", "bus", "metro", "aviation", "traffic"]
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

# Fetch + process article
def fetch_html(url):
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        return response.text
    except Exception as e:
        print(f"✖ Error fetching URL {url}: {e}")
        return ""

def extract_text_and_title(html):
    soup = BeautifulSoup(html, "html.parser")
    title = soup.title.string.strip() if soup.title else "No Title"
    paragraphs = soup.find_all("p")
    text = "\n".join(p.get_text().strip() for p in paragraphs)
    return title, text

def process_and_save_article(url, user_id, source_name, lang_code, title=None, description=None):
    html = fetch_html(url)
    title_from_html, text = extract_text_and_title(html)

    final_title = title or title_from_html
    if description and not text.strip():
        text = description

    if not text.strip():
        print(f"⚠ No text found for URL: {url}")
        return None

    tonality = nlp_sentiment(text)
    depts = department_tags(text)

    record = {
        "userId": user_id,
        "url": url,
        "title": final_title,
        "source": source_name,
        "language": lang_code,
        "crawl_ts": datetime.now(timezone.utc).isoformat(),
        "text_snippet": text[:200] + ("..." if len(text) > 200 else ""),
        "full_text_length": len(text),
        "tonality": tonality["label"],
        "tonality_detail": {"score": tonality["score"]},
        "department_tags": depts
    }

    try:
        articles_collection.insert_one(record)
        print(f"✅ Saved [{lang_code}] article: {final_title}")
        return record
    except Exception as e:
        print(f" Error saving article: {e}")
        return None

# Helpers
def serialize_doc(doc):
    doc['_id'] = str(doc['_id'])
    return doc

def send_email_alert(to_email, subject, body, from_email, from_password):
    msg = MIMEText(body, "plain", "utf-8")
    msg["Subject"] = subject
    msg["From"] = from_email
    msg["To"] = to_email
    try:
        with smtplib.SMTP("smtp.gmail.com", 587) as server:
            server.starttls()
            server.login(from_email, from_password)
            server.sendmail(from_email, [to_email], msg.as_string())
        print(f"📧 Alert sent to {to_email}")
    except Exception as e:
        print("⚠ Email error:", e)

# --- API ---
@app.route('/api/signup', methods=['POST'])
def signup():
    data = request.json
    email = data.get('email')
    password = data.get('password')
    if not email or not password:
        return jsonify({"error": "Email and password required"}), 400
    if users_collection.find_one({"email": email}):
        return jsonify({"error": "User already exists"}), 409
    hashed_password = generate_password_hash(password)
    result = users_collection.insert_one({"email": email, "password": hashed_password})
    return jsonify({"message": "User created", "userId": str(result.inserted_id), "email": email}), 201

@app.route('/api/login', methods=['POST'])
def login():
    data = request.json
    email = data.get('email')
    password = data.get('password')
    if not email or not password:
        return jsonify({"error": "Email and password required"}), 400
    user_doc = users_collection.find_one({"email": email})
    if not user_doc or not check_password_hash(user_doc['password'], password):
        return jsonify({"error": "Invalid credentials"}), 401
    return jsonify({"message": "Logged in", "userId": str(user_doc['_id']), "email": user_doc['email']}), 200

@app.route('/api/articles', methods=['GET'])
def get_articles():
    try:
        user_id_str = request.args.get('userId')
        lang_code = request.args.get('language')
        if not user_id_str:
            return jsonify({"error": "User ID required"}), 400
        query_filter = {"userId": user_id_str}
        if lang_code:
            query_filter["language"] = lang_code
        articles = list(articles_collection.find(query_filter).sort("crawl_ts", -1))
        return jsonify([serialize_doc(art) for art in articles])
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/crawl', methods=['POST'])
def crawl_news():
    data = request.json
    user_id = data.get('userId')
    lang_code = data.get('language')  # optional
    if not user_id:
        return jsonify({"error": "User ID required"}), 400

    # ✅ Feeds: English (RSS) + Regional (NewsData.io API)
    REGIONAL_FEEDS = {
        "en": [
            {"source_name": "Times of India", "url": "https://timesofindia.indiatimes.com/rssfeedstopstories.cms"},
            {"source_name": "The Hindu", "url": "https://www.thehindu.com/feeder/default.rss"}
        ],
        "ta": {"name": "Tamil News", "lang": "ta"},
        "te": {"name": "Telugu News", "lang": "te"},
        "bn": {"name": "Bengali News", "lang": "bn"},
        "ml": {"name": "Malayalam News", "lang": "ml"}
    }

    # Update user crawl timestamp
    users_collection.update_one(
        {"_id": ObjectId(user_id)},
        {"$set": {"last_crawl_ts": datetime.now(timezone.utc)}}
    )

    articles_by_lang = {lang: [] for lang in REGIONAL_FEEDS.keys()}

    # English (RSS)
    for feed_info in REGIONAL_FEEDS["en"]:
        feed = feedparser.parse(feed_info["url"])
        for entry in feed.entries:
            articles_by_lang["en"].append({
                "url": entry.link,
                "source_name": feed_info["source_name"],
                "lang_code": "en"
            })

    # Regional (NewsData.io)
    for lang in ["ta", "te", "bn", "ml"]:
        api_url = f"https://newsdata.io/api/1/news?apikey={NEWSDATA_API_KEY}&language={lang}"
        try:
            resp = requests.get(api_url, timeout=10)
            data = resp.json()
            for item in data.get("results", []):
                articles_by_lang[lang].append({
                    "url": item.get("link"),
                    "source_name": item.get("source_id", REGIONAL_FEEDS[lang]["name"]),
                    "lang_code": lang,
                    "title": item.get("title"),
                    "description": item.get("description")
                })
        except Exception as e:
            print(f"⚠ NewsData API error for {lang}: {e}")

    existing_urls = {item.get("url") for item in articles_collection.find({"userId": user_id}, {"url": 1})}
    neg_articles = []
    processed_count = 0
    MAX_TOTAL = 40

    langs = list(articles_by_lang.keys())
    while processed_count < MAX_TOTAL and any(articles_by_lang.values()):
        for lang in langs:
            if processed_count >= MAX_TOTAL:
                break
            if articles_by_lang[lang]:
                article_info = articles_by_lang[lang].pop(0)
                url = article_info.get("url")
                if url and url not in existing_urls:
                    saved_article = process_and_save_article(
                        url=url,
                        user_id=user_id,
                        source_name=article_info.get("source_name"),
                        lang_code=lang,
                        title=article_info.get("title"),
                        description=article_info.get("description")
                    )
                    existing_urls.add(url)
                    processed_count += 1
                    if saved_article and saved_article["tonality"] == "negative":
                        neg_articles.append(saved_article)

    # Send email alerts for negative news
    if neg_articles:
        user_doc = users_collection.find_one({"_id": ObjectId(user_id)})
        to_email = user_doc.get("email")
        if to_email and SENDER_EMAIL and SENDER_PASSWORD:
            for article in neg_articles[:5]:
                subject = f"News Alert: Negative news detected ({', '.join(article['department_tags'])})"
                body = f"Title: {article['title']}\n\nDepartments: {', '.join(article['department_tags'])}\nURL: {article['url']}\n\nSnippet:\n{article['text_snippet']}"
                send_email_alert(to_email, subject, body, SENDER_EMAIL, SENDER_PASSWORD)

    return jsonify({"message": f"Crawling done, saved {processed_count} articles"}), 200

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5001)
