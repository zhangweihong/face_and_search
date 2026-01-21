import os
from urllib.parse import quote

def get_database_uri():
    driver = os.environ.get('DB_DRIVER') or 'mysql'
    
    if driver == 'sqlite':
        return 'sqlite:///face_system.db'
    
    host = os.environ.get('DB_HOST') or 'localhost'
    port = int(os.environ.get('DB_PORT') or 3307)
    user = os.environ.get('DB_USER') or 'your_db_user'
    password = quote(os.environ.get('DB_PASSWORD') or '', safe='')
    database = os.environ.get('DB_NAME') or 'face_system'
    
    return f"{driver}+pymysql://{user}:{password}@{host}:{port}/{database}?charset=utf8mb4"

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    
    DATABASE_DRIVER = os.environ.get('DB_DRIVER') or 'mysql'
    DB_HOST = os.environ.get('DB_HOST') or 'localhost'
    DB_PORT = int(os.environ.get('DB_PORT') or 3307)
    DB_USER = os.environ.get('DB_USER') or 'your_db_user'
    DB_PASSWORD = os.environ.get('DB_PASSWORD') or ''
    DB_NAME = os.environ.get('DB_NAME') or 'face_system'
    
    SQLALCHEMY_DATABASE_URI = get_database_uri()
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    UPLOAD_FOLDER = os.environ.get('UPLOAD_FOLDER') or 'static/uploads'
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024
    
    QDRANT_URL = os.environ.get('QDRANT_URL') or 'http://192.168.4.5:6333'
    QDRANT_COLLECTION = os.environ.get('QDRANT_COLLECTION') or 'face_collection'
    
    FACE_CONFIDENCE_THRESHOLD = float(os.environ.get('FACE_CONFIDENCE_THRESHOLD') or 0.8)
    FACE_SEARCH_THRESHOLD = float(os.environ.get('FACE_SEARCH_THRESHOLD') or 0.6)
    FACE_VECTOR_SIZE = int(os.environ.get('FACE_VECTOR_SIZE') or 128)
    
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp'}

class DevelopmentConfig(Config):
    DEBUG = True

class ProductionConfig(Config):
    DEBUG = False

config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
