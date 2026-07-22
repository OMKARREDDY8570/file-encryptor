import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'secure-encryptor-ultra-secret-key-2026-change-in-prod!')
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))
    
    # Upload & Storage Config
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'static', 'uploads')
    MAX_CONTENT_LENGTH = int(os.environ.get('MAX_CONTENT_LENGTH', 100 * 1024 * 1024)) # 100 MB default
    
    # Database Configuration (PostgreSQL ready for Render, SQLite local fallback)
    DATABASE_URL = os.environ.get('DATABASE_URL')
    if DATABASE_URL and DATABASE_URL.startswith("postgres://"):
        DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)
    
    SQLALCHEMY_DATABASE_URI = DATABASE_URL or f"sqlite:///{os.path.join(BASE_DIR, 'instance', 'encryptor.db')}"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Security & Cleanup
    CLEANUP_INTERVAL_MINUTES = int(os.environ.get('CLEANUP_INTERVAL_MINUTES', 30))
    FILE_EXPIRY_MINUTES = int(os.environ.get('FILE_EXPIRY_MINUTES', 60))
    PBKDF2_ITERATIONS = 100000
