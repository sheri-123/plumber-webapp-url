from mongoengine import connect
from pymongo import MongoClient
import os
from urllib.parse import quote_plus
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

MONGO_USER = os.getenv("MONGO_USER")
MONGO_PASS = os.getenv("MONGO_PASS")
MONGO_HOST = os.getenv("MONGO_HOST")
MONGO_DB = os.getenv("MONGO_DB")

MONGO_PASS_ENCODED = quote_plus(MONGO_PASS) if MONGO_PASS else ''

MONGODB_URI = (
    f"mongodb+srv://{MONGO_USER}:{MONGO_PASS_ENCODED}"
    f"@{MONGO_HOST}/{MONGO_DB}?retryWrites=true&w=majority&appName=test"
)

# ✅ Global client
mongo_client = None

def init_mongo():
    global mongo_client
    try:
        # MongoEngine (for Document models)
        connect(
            db=MONGO_DB,
            host=MONGODB_URI,
            alias="default",
            serverSelectionTimeoutMS=5000
        )

        # Pymongo client (for collections)
        mongo_client = MongoClient(MONGODB_URI)
        print("✅ MongoDB connected successfully")
        return True
    except Exception as e:
        print("❌ Mongo init error:", e)
        return False

def get_mongo_collection(collection_name):
    """Return pymongo collection by name"""
    global mongo_client
    if not mongo_client:
        mongo_client = MongoClient(MONGODB_URI)
    return mongo_client[MONGO_DB][collection_name]
