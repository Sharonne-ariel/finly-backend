import os
from datetime import timedelta
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    """Base configuration for Finly"""
    
    # Flask configuration
    SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'CHANGE_THIS_SECRET_KEY_IN_PRODUCTION')
    DEBUG = os.getenv('FLASK_DEBUG', 'False') == 'True'
    
    # MySQL database configuration
    DB_USER = os.getenv('DB_USER', 'your_db_user')
    DB_PASSWORD = os.getenv('DB_PASSWORD', 'YOUR_PASSWORD_HERE')
    DB_HOST = os.getenv('DB_HOST', 'localhost')
    DB_PORT = os.getenv('DB_PORT', '3306')
    DB_NAME = os.getenv('DB_NAME', 'finly_db')
    
    # SQLAlchemy URI for MySQL
    SQLALCHEMY_DATABASE_URI = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ECHO = DEBUG  # Display SQL queries in debug mode
    
    # JWT configuration
    JWT_SECRET_KEY = SECRET_KEY
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=int(os.getenv('JWT_ACCESS_TOKEN_EXPIRES', 24)))
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(hours=int(os.getenv('JWT_REFRESH_TOKEN_EXPIRES', 720)))
    JWT_TOKEN_LOCATION = ['headers']
    JWT_HEADER_NAME = 'Authorization'
    JWT_HEADER_TYPE = 'Bearer'
    
    # CORS configuration
    CORS_ORIGINS = os.getenv('FRONTEND_URL', 'http://localhost:3000').split(',')
    
    # Rate limiting
    RATELIMIT_STORAGE_URL = "memory://"
    RATELIMIT_STRATEGY = "fixed-window"
    
class DevelopmentConfig(Config):
    """Configuration for development"""
    DEBUG = True
    TESTING = False

class ProductionConfig(Config):
    """Configuration for production"""
    DEBUG = False
    TESTING = False
    # In production, use secure environment variables

class TestingConfig(Config):
    """Configuration for testing"""
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"  # In-memory database for tests

# Configuration dictionary
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}