"""
Configuration module for the RSS to Telegram bot.

All values are read from environment variables. A `.env` file in the project
root is loaded automatically at import time if present; values already set in
the real environment take precedence over `.env` entries.

Copy `.env.example` to `.env` and fill in your values. See CONFIG.md for the
full reference.
"""
import os
from typing import List

from dotenv import load_dotenv

load_dotenv()

# Telegram Bot Configuration
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN", "")
TELEGRAM_CHAT_ID = int(os.getenv("TELEGRAM_CHAT_ID", "0"))

# RSS Feed Configuration
RSS_FEED_URLS: List[str] = [
    url.strip() for url in os.getenv("RSS_FEED_URLS", "").split(",") if url.strip()
]
RSS_POLL_INTERVAL = int(os.getenv("RSS_POLL_INTERVAL", "97"))  # prime number to avoid synchronized polling

# Truth Social Configuration
TRUTH_SOCIAL_USERS: List[str] = [
    user.strip() for user in os.getenv("TRUTH_SOCIAL_USERS", "").split(",") if user.strip()
]
TRUTH_SOCIAL_POLL_INTERVAL = int(os.getenv("TRUTH_SOCIAL_POLL_INTERVAL", "60"))
TRUTH_SOCIAL_LOOKBACK_SECONDS = int(os.getenv("TRUTH_SOCIAL_LOOKBACK_SECONDS", "86400"))
TRUTHSOCIAL_USERNAME = os.getenv("TRUTHSOCIAL_USERNAME", "")
TRUTHSOCIAL_PASSWORD = os.getenv("TRUTHSOCIAL_PASSWORD", "")

# Logging Configuration
LOG_DIRECTORY = os.getenv("LOG_DIRECTORY", "log")
LOG_LEVEL = os.getenv("LOG_LEVEL", "DEBUG")
LOG_BACKUP_COUNT = int(os.getenv("LOG_BACKUP_COUNT", "7"))

# Message Service Configuration
MESSAGE_SERVICE_SLEEP_INTERVAL = int(os.getenv("MESSAGE_SERVICE_SLEEP_INTERVAL", "1"))
