import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    """Application configuration"""
    DEBUG = os.getenv('DEBUG', 'False') == 'True'
    FLASK_ENV = os.getenv('FLASK_ENV', 'development')
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    
    # API Keys
    RUNWAY_API_KEY = os.getenv('RUNWAY_API_KEY', '')
    
    # Video Generation
    OUTPUT_DIR = os.getenv('OUTPUT_DIR', './generated_videos')
    MAX_VIDEO_LENGTH = int(os.getenv('MAX_VIDEO_LENGTH', '60'))  # seconds
    VIDEO_WIDTH = int(os.getenv('VIDEO_WIDTH', '512'))
    VIDEO_HEIGHT = int(os.getenv('VIDEO_HEIGHT', '512'))
    FPS = int(os.getenv('FPS', '24'))
    
    # File Upload
    MAX_CONTENT_LENGTH = 500 * 1024 * 1024  # 500MB max
    ALLOWED_EXTENSIONS = {'txt', 'json'}
    
    # CORS
    CORS_ORIGINS = os.getenv('CORS_ORIGINS', 'http://localhost:5000').split(',')
