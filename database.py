"""
Database connection management for MongoDB.
Provides a singleton database connection instance.
"""
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError
import logging
from config import config

logger = logging.getLogger(__name__)

# Global database connection
_client = None
_db = None


def get_database():
    """
    Get or create database connection.
    Uses singleton pattern to reuse connection.
    
    Returns:
        Database instance
        
    Raises:
        ConnectionFailure: If unable to connect to MongoDB
    """
    global _client, _db
    
    if _db is not None:
        return _db
    
    try:
        _client = MongoClient(
            config.MONGODB_URI,
            serverSelectionTimeoutMS=5000  # 5 second timeout
        )
        # Test connection
        _client.admin.command('ping')
        _db = _client[config.MONGODB_DATABASE]
        logger.info("Successfully connected to MongoDB")
        return _db
    except (ConnectionFailure, ServerSelectionTimeoutError) as e:
        logger.error(f"Failed to connect to MongoDB: {e}")
        raise ConnectionFailure(f"Unable to connect to MongoDB: {e}")


def close_connection():
    """Close the database connection."""
    global _client, _db
    if _client:
        _client.close()
        _client = None
        _db = None
        logger.info("MongoDB connection closed")
