import os
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv

# Load env variables
load_dotenv(os.path.join(os.path.dirname(os.path.dirname(__file__)), ".env"))

MONGODB_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017/")

# Global client
client = AsyncIOMotorClient(MONGODB_URI)
db = client.osc_navigator

# Dependency to get db
def get_db():
    return db
