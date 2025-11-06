import matplotlib.pyplot as plt
from pymongo import MongoClient
from pymongo.server_api import ServerApi
import os
from dotenv import load_dotenv
import certifi

# --- 1. Connect to MongoDB (Copied from app.py) ---
print("🔹 Connecting to MongoDB...")
load_dotenv()
MONGO_URI = os.getenv("MONGO_URI")

if not MONGO_URI:
    raise Exception("MONGO_URI not set")

try:
    client = MongoClient(MONGO_URI, server_api=ServerApi('1'), tlsCAFile=certifi.where())
    db = client.get_database("news_crawler_app")
    articles_collection = db.get_collection("articles")
    client.admin.command('ping')
    print("✅ Connected to MongoDB Atlas!")
except Exception as e:
    print(f"Error connecting to MongoDB: {e}")
    exit(1)

# --- 2. Plot Sentiment Distribution (Pie Chart) ---
print("🔹 Generating sentiment pie chart...")
pipeline_sentiment = [
    {"$group": {"_id": "$tonality", "count": {"$sum": 1}}}
]
sentiment_data = list(articles_collection.aggregate(pipeline_sentiment))

if sentiment_data:
    labels = [s['_id'] for s in sentiment_data]
    sizes = [s['count'] for s in sentiment_data]
    colors = ['#ef4444' if l == 'negative' else '#22c55e' if l == 'positive' else '#6b7280' for l in labels] # Red, Green, Gray

    plt.figure(figsize=(6, 6))
    plt.pie(sizes, labels=labels, autopct='%1.1f%%', startangle=90, colors=colors)
    plt.title('Distribution of Article Sentiment')
    plt.axis('equal') # Equal aspect ratio ensures that pie is drawn as a circle.
    plt.savefig('sentiment_distribution.png')
    print("✅ Graph saved as 'sentiment_distribution.png'")
else:
    print("No sentiment data found to plot.")

# --- 3. Plot Department Distribution (Bar Chart) ---
print("🔹 Generating department bar chart...")
pipeline_dept = [
    {"$unwind": "$department_tags"},
    {"$group": {"_id": "$department_tags", "count": {"$sum": 1}}},
    {"$sort": {"count": -1}}
]
dept_data = list(articles_collection.aggregate(pipeline_dept))

if dept_data:
    depts = [d['_id'] for d in dept_data]
    counts = [d['count'] for d in dept_data]

    plt.figure(figsize=(10, 6))
    plt.bar(depts, counts, color='#1f77b4')
    plt.ylabel('Number of Articles')
    plt.title('Article Count by Department')
    plt.xticks(rotation=45, ha='right') # Rotate labels for readability
    plt.tight_layout()
    plt.savefig('department_distribution.png')
    print("✅ Graph saved as 'department_distribution.png'")
else:
    print("No department data found to plot.")