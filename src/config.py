"""Configuration management."""

import os
from dotenv import load_dotenv

load_dotenv()

# API Configuration
API_KEY = os.getenv("API_KEY", "")
API_SECRET = os.getenv("API_SECRET", "")
API_BASE_URL = os.getenv("API_BASE_URL", "https://api.example.com")

# App Configuration
DEBUG = os.getenv("DEBUG", "False") == "True"
