"""
Configuration settings for Research Assistant
"""
import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    """Application configuration"""

    # ============================
    # API Keys
    # ============================
    OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
    OPENROUTER_ENDPOINT = os.getenv("OPENROUTER_ENDPOINT", "https://api.openrouter.ai/api/v1")
    TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")

    # Flask secret
    FLASK_SECRET_KEY = os.getenv("FLASK_SECRET_KEY", "dev-secret-key")

    # ============================
    # LLM / Model Settings
    # ============================
    LLM_MODEL = os.getenv("OPENROUTER_MODEL", "gpt-4o-mini")
    LLM_TEMPERATURE = 0.7
    MAX_TOKENS = 1500

    # ============================
    # Search Settings
    # ============================
    MAX_SEARCH_RESULTS = 5
    SEARCH_TIMEOUT = 10

    # ============================
    # App Settings
    # ============================
    DEBUG = True
    MAX_QUERY_LENGTH = 500

    # ============================
    # Validation
    # ============================
    @staticmethod
    def validate():
        """Validate required runtime variables."""
        if not os.getenv("OPENROUTER_API_KEY"):
            raise ValueError("OPENROUTER_API_KEY missing in environment (.env).")

        if not os.getenv("TAVILY_API_KEY"):
            raise ValueError("TAVILY_API_KEY missing in environment (.env).")
