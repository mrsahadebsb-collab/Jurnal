"""
Configuration module for Barman Trading Journal Backend.
Environment-based configuration with sensible defaults.
"""

import os
from pathlib import Path
from dotenv import load_dotenv


# Load environment variables from .env file
env_path = Path(__file__).parent.parent / ".env"
if env_path.exists():
    load_dotenv(env_path, override=True)

# Base directory
BASE_DIR = Path(__file__).parent.parent


# Settings namespace
class Settings:
    """Settings configuration namespace."""
    
    # Application
    APP_NAME: str = "Barman Trading Journal API"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = os.getenv("DEBUG", "False").lower() == "true"
    
    # Server settings
    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv("PORT", "8000"))
    
    # API settings
    API_V1_STR: str = "/api/v1"
    
    # Security settings
    SECRET_KEY: str = os.getenv("SECRET_KEY")
    if not SECRET_KEY:
        raise ValueError("SECRET_KEY environment variable not set")
    
    ALGORITHM: str = os.getenv("ALGORITHM", "HS256")
    
    # Token settings
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "15"))
    REFRESH_TOKEN_EXPIRE_DAYS: int = int(os.getenv("REFRESH_TOKEN_EXPIRE_DAYS", "30"))
    
    # Database settings
    DB_TYPE: str = os.getenv("DB_TYPE", "postgresql")
    # Use absolute path for SQLite database
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL", 
        f"sqlite:///{str(BASE_DIR / 'data' / 'database.sqlite')}"
    ).replace("\\", "/")
    
    # Pool settings (for PostgreSQL)
    POOL_SIZE: int = int(os.getenv("POOL_SIZE", "10"))
    MAX_OVERFLOW: int = int(os.getenv("MAX_OVERFLOW", "20"))
    
    # CORS settings
    FRONTEND_URL: str = os.getenv("FRONTEND_URL", "http://localhost:3000")
    BACKEND_URL: str = os.getenv("BACKEND_URL", "http://localhost:8000")
    
    # Allowed origins
    ALLOWED_ORIGINS: list = [
        FRONTEND_URL,
        BACKEND_URL,
    ]
    
    # Allowed methods
    ALLOWED_METHODS: list = ["*"]
    ALLOWED_HEADERS: list = ["*"]
    
    # Logging
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    
    # File upload settings
    MAX_FILE_SIZE: int = int(os.getenv("MAX_FILE_SIZE", "10485760"))  # 10MB
    UPLOAD_DIR: Path = BASE_DIR / "uploads"
    
    def __init__(self):
        # Ensure upload directory exists
        self.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    
    def __repr__(self):
        return f"Settings(DEBUG={self.DEBUG}, DB_TYPE={self.DB_TYPE})"


# Create singleton instance
settings = Settings()

# Also expose module-level variables for backward compatibility
DEBUG = settings.DEBUG
APP_NAME = settings.APP_NAME
APP_VERSION = settings.APP_VERSION
API_V1_STR = settings.API_V1_STR
SECRET_KEY = settings.SECRET_KEY
ALGORITHM = settings.ALGORITHM
ACCESS_TOKEN_EXPIRE_MINUTES = settings.ACCESS_TOKEN_EXPIRE_MINUTES
REFRESH_TOKEN_EXPIRE_DAYS = settings.REFRESH_TOKEN_EXPIRE_DAYS
DB_TYPE = settings.DB_TYPE
DATABASE_URL = settings.DATABASE_URL
POOL_SIZE = settings.POOL_SIZE
MAX_OVERFLOW = settings.MAX_OVERFLOW
FRONTEND_URL = settings.FRONTEND_URL
BACKEND_URL = settings.BACKEND_URL
ALLOWED_ORIGINS = settings.ALLOWED_ORIGINS
ALLOWED_METHODS = settings.ALLOWED_METHODS
ALLOWED_HEADERS = settings.ALLOWED_HEADERS
LOG_LEVEL = settings.LOG_LEVEL
MAX_FILE_SIZE = settings.MAX_FILE_SIZE