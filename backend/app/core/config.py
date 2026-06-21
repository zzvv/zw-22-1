from pydantic_settings import BaseSettings
from dotenv import load_dotenv
import os

load_dotenv()

class Settings(BaseSettings):
    DATABASE_URL: str = os.getenv('DATABASE_URL', 'mysql+pymysql://root:123456@localhost/pet_crm_db')
    SECRET_KEY: str = os.getenv('SECRET_KEY', 'change-me-secret-key')
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24

settings = Settings()
