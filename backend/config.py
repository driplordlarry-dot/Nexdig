import os
from datetime import timedelta
from dotenv import load_dotenv

# Load environment variables from backend/.env if present.
load_dotenv(os.path.join(os.path.dirname(__file__), '.env'))

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'your-secret-key-here-change-in-production'
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))
    DEFAULT_SQLITE_PATH = os.path.join(BASE_DIR, 'instance', 'dochub.db')
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or f"sqlite:///{DEFAULT_SQLITE_PATH.replace(os.sep, '/')}"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    UPLOAD_FOLDER = 'uploads'
    MAX_CONTENT_LENGTH = 50 * 1024 * 1024  # 50MB max file size
    ALLOWED_EXTENSIONS = {'pdf', 'doc', 'docx', 'xls', 'xlsx', 'ppt', 'pptx', 'txt', 'png', 'jpg', 'jpeg'}
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY') or 'jwt-secret-key-change-in-production'
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=1)
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(days=30)
    PLAN_LIMITS = {
        'free': {
            'max_documents': 100,
            'max_storage_mb': 5120,   # 5GB
            'max_workflows': 3
        },
        'pro': {
            'max_documents': 10000,
            'max_storage_mb': 102400,  # 100GB
            'max_workflows': 100
        },
        'business': {
            'max_documents': None,
            'max_storage_mb': None,
            'max_workflows': None
        }
    }
    ORGANIZATION_TYPES = {'general', 'school', 'clinic', 'ngo', 'legal', 'real_estate', 'sme'}
    
class DevelopmentConfig(Config):
    DEBUG = True

class ProductionConfig(Config):
    DEBUG = False
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL')

config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
