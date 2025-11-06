from pymongo import MongoClient
from pymongo.server_api import ServerApi
import certifi
import os
from dotenv import load_dotenv

# Load your .env file so MONGO_URI is available
load_dotenv()

# Get Mongo URI from environment
MONGO_URI = os.getenv("MONGO_URI")

if not MONGO_URI:
    raise Exception(" MONGO_URI not set. Please add it to your .env file.")

try:
    # Connect to MongoDB Atlas
    client = MongoClient(MONGO_URI, server_api=ServerApi('1'), tlsCAFile=certifi.where())
    db = client.get_database("news_crawler_app")
    articles_collection = db.get_collection("articles")

    # Delete all documents
    result = articles_collection.delete_many({})
    print(f"✅ Deleted {result.deleted_count} documents from 'articles' collection.")

except Exception as e:
    print(" Error:", e)
