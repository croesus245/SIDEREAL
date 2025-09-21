from dotenv import load_dotenv
import os

load_dotenv()

class Config:
    SECRET_KEY = os.getenv('SECRET_KEY')
    # Fix: properly format database URI
    SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://{}:{}@{}/{}'.format(
        os.getenv('MYSQL_USER'),
        os.getenv('MYSQL_PASSWORD').replace('@', '%40'),  # URL encode @ symbol
        os.getenv('MYSQL_HOST'),
        os.getenv('MYSQL_DB')
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False