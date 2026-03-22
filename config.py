import os
from dotenv import load_dotenv

basedir = os.path.abspath(os.path.dirname(__file__))
load_dotenv(os.path.join(basedir, '.env'))

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'hard-to-guess-string'
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'sqlite:///' + os.path.join(basedir, 'database.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    HUGGINGFACE_API_KEY = os.environ.get('HUGGINGFACE_API_KEY')
    UPLOAD_FOLDER = os.path.join(basedir, 'static', 'generated_images')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB max upload size
