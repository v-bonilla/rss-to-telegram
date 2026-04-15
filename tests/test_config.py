"""
Tests for the configuration system.
"""
import importlib
import os
import unittest
from unittest.mock import patch


class TestConfigSystem(unittest.TestCase):
    """Test cases for the configuration system."""

    @patch.dict(os.environ, {}, clear=True)
    def test_config_defaults(self):
        """With no env vars set, defaults should be empty/zero placeholders."""
        import rss_to_telegram.config
        importlib.reload(rss_to_telegram.config)
        from rss_to_telegram.config import (
            TELEGRAM_TOKEN,
            TELEGRAM_CHAT_ID,
            RSS_FEED_URLS,
            TRUTH_SOCIAL_USERS,
            TRUTH_SOCIAL_LOOKBACK_SECONDS,
            TRUTHSOCIAL_USERNAME,
            TRUTHSOCIAL_PASSWORD,
            LOG_DIRECTORY,
        )

        self.assertEqual(TELEGRAM_TOKEN, "")
        self.assertEqual(TELEGRAM_CHAT_ID, 0)
        self.assertEqual(RSS_FEED_URLS, [])
        self.assertEqual(TRUTH_SOCIAL_USERS, [])
        self.assertEqual(TRUTH_SOCIAL_LOOKBACK_SECONDS, 86400)
        self.assertEqual(TRUTHSOCIAL_USERNAME, "")
        self.assertEqual(TRUTHSOCIAL_PASSWORD, "")
        self.assertEqual(LOG_DIRECTORY, "log")

    @patch.dict(os.environ, {
        "TELEGRAM_TOKEN": "test-token",
        "TELEGRAM_CHAT_ID": "12345",
        "TRUTHSOCIAL_USERNAME": "test_user",
        "TRUTHSOCIAL_PASSWORD": "test_pass",
        "RSS_FEED_URLS": "https://example.com/a.rss,https://example.com/b.rss",
        "TRUTH_SOCIAL_USERS": "alice,bob",
    }, clear=True)
    def test_environment_variables(self):
        """Environment variables should populate configuration."""
        import rss_to_telegram.config
        importlib.reload(rss_to_telegram.config)

        from rss_to_telegram.config import (
            TELEGRAM_TOKEN,
            TELEGRAM_CHAT_ID,
            TRUTHSOCIAL_USERNAME,
            TRUTHSOCIAL_PASSWORD,
            RSS_FEED_URLS,
            TRUTH_SOCIAL_USERS,
        )
        self.assertEqual(TELEGRAM_TOKEN, "test-token")
        self.assertEqual(TELEGRAM_CHAT_ID, 12345)
        self.assertEqual(TRUTHSOCIAL_USERNAME, "test_user")
        self.assertEqual(TRUTHSOCIAL_PASSWORD, "test_pass")
        self.assertEqual(
            RSS_FEED_URLS,
            ["https://example.com/a.rss", "https://example.com/b.rss"],
        )
        self.assertEqual(TRUTH_SOCIAL_USERS, ["alice", "bob"])


if __name__ == "__main__":
    unittest.main()
