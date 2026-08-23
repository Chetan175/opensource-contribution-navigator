import os
from pymongo import MongoClient
from dotenv import load_dotenv

# Load env variables
load_dotenv(os.path.join(os.path.dirname(os.path.dirname(__file__)), ".env"))

MONGODB_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017/")

# Global client
client = MongoClient(MONGODB_URI)
db = client.osc_navigator

# Dependency to get db
def get_db():
    return db
