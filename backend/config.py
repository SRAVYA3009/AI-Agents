import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # UF Navigator API
    UF_NAVIGATOR_API_KEY = os.getenv("UF_NAVIGATOR_API_KEY", "test-key")
    UF_NAVIGATOR_MODEL = os.getenv("UF_NAVIGATOR_MODEL", "llama-3.1-8b-instruct")
    UF_NAVIGATOR_URL = "https://api.ai.it.ufl.edu/v1/chat/completions"
    
    # Agromonitoring API (Satellite)
    AGROMONITORING_API_KEY = os.getenv("AGROMONITORING_API_KEY", "test-key")
    AGROMONITORING_URL = "https://api.agromonitoring.com/agro/1.0"
    
    # OpenWeatherMap API
    OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY", "test-key")
    OPENWEATHER_URL = "https://api.openweathermap.org/data/2.5"
    
    # Email Configuration
    SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.gmail.com")
    SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
    SENDER_EMAIL = os.getenv("SENDER_EMAIL", "test@gmail.com")
    SENDER_PASSWORD = os.getenv("SENDER_PASSWORD", "test-password")
    
    # Database
    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./agriculture.db")
    
    # Server
    API_HOST = os.getenv("API_HOST", "0.0.0.0")
    API_PORT = int(os.getenv("API_PORT", "8000"))
    DEBUG = os.getenv("DEBUG", "True").lower() == "true"
    
    # ML Model
    MODEL_PATH = os.getenv("MODEL_PATH", "ml_models/crop_health_model.h5")

config = Config()