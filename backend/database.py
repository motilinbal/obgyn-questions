from pymongo import MongoClient
from typing import Optional

_client: Optional[MongoClient] = None


def get_database() -> MongoClient:
    """Get MongoDB client instance."""
    global _client
    if _client is None:
        _client = MongoClient('mongodb://localhost:27017/')
    return _client


def get_db():
    """Get the obgyn database."""
    return get_database()['obgyn']
