
import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or os.environ.get('SESSION_SECRET') or 'dev-secret-key-change-in-production'
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or 'sqlite:///supermarket.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        "pool_recycle": 300,
        "pool_pre_ping": True,
    }
    WTF_CSRF_ENABLED = False
    
    # Production settings
    if os.environ.get('FLASK_ENV') == 'production':
        DEBUG = False
        TESTING = False
    else:
        DEBUG = True
        TESTING = False
