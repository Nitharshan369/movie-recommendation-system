"""
Configuration management for the Movie Recommendation API.
Loads settings from environment variables with sensible defaults.
"""
import os
from dotenv import load_dotenv
from urllib.parse import quote_plus

# Load environment variables from .env file
load_dotenv()


class Config:
    """Application configuration class."""
    
    # MongoDB Configuration
    MONGODB_USERNAME = os.getenv("MONGODB_USERNAME", "")
    MONGODB_PASSWORD = os.getenv("MONGODB_PASSWORD", "")
    MONGODB_CLUSTER = os.getenv("MONGODB_CLUSTER", "")
    MONGODB_DATABASE = os.getenv("MONGODB_DATABASE", "movie_recommendation")
    
    @property
    def MONGODB_URI(self):
        """Build MongoDB connection URI."""
        if not self.MONGODB_PASSWORD:
            raise ValueError("MONGODB_PASSWORD environment variable is required")
        
        encoded_password = quote_plus(self.MONGODB_PASSWORD)
        return (
            f"mongodb+srv://{self.MONGODB_USERNAME}:{encoded_password}"
            f"@{self.MONGODB_CLUSTER}/?retryWrites=true&w=majority"
        )
    
    # Flask Configuration
    FLASK_ENV = os.getenv("FLASK_ENV", "development")
    FLASK_DEBUG = os.getenv("FLASK_DEBUG", "False").lower() == "true"
    FLASK_HOST = os.getenv("FLASK_HOST", "127.0.0.1")
    FLASK_PORT = int(os.getenv("FLASK_PORT", "5000"))
    
    # CORS Configuration
    CORS_ORIGINS = os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",")
    
    # Recommendation Algorithm Configuration
    DEFAULT_TOP_N = int(os.getenv("DEFAULT_TOP_N", "5"))
    DEFAULT_K_NEIGHBORS = int(os.getenv("DEFAULT_K_NEIGHBORS", "10"))


# Create a config instance
config = Config()
