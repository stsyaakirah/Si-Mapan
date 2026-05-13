import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.environ.get('FLASK_SECRET_KEY', 'dev-fallback-key')
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL', 'sqlite:///simapan.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    CLAUDE_API_KEY = os.environ.get('CLAUDE_API_KEY', '')
    CLAUDE_MOCK_MODE = os.environ.get('CLAUDE_MOCK_MODE', 'true').lower() == 'true'
    DEBUG = os.environ.get('FLASK_DEBUG', 'false').lower() == 'true'
