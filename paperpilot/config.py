"""Configuration management for PaperPilot."""

import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    """Central configuration loaded from environment variables."""

    def __init__(self):
        self.openai_api_key = os.getenv("OPENAI_API_KEY", "")
        self.openai_base_url = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
        self.model_name = os.getenv("MODEL_NAME", "gpt-4o-mini")
        self.smart_model_name = os.getenv("SMART_MODEL_NAME", "gpt-4o")
        self.max_search_results = int(os.getenv("MAX_SEARCH_RESULTS", "10"))
        self.max_review_rounds = int(os.getenv("MAX_REVIEW_ROUNDS", "3"))
        self.temperature = float(os.getenv("TEMPERATURE", "0.4"))

    def validate(self):
        if not self.openai_api_key:
            raise ValueError("OPENAI_API_KEY is required. Set it in .env file.")
