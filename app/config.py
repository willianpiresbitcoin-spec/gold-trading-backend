import os
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

load_dotenv()

class Settings(BaseSettings):
    # API
    API_TITLE: str = "Gold Trading Pro AI"
    API_VERSION: str = "3.0.0"
    
    # Security
    SECRET_KEY: str = os.getenv("SECRET_KEY", "sua-chave-super-secreta-aqui")
    API_KEYS: list = os.getenv("API_KEYS", "key1,key2,key3").split(",")
    
    # AI Models
    MODEL_PATH: str = os.getenv("MODEL_PATH", "./models")
    USE_GPU: bool = os.getenv("USE_GPU", "False").lower() == "true"
    
    # External APIs
    NEWS_API_KEY: str = os.getenv("NEWS_API_KEY", "")
    
    class Config:
        env_file = ".env"

settings = Settings()