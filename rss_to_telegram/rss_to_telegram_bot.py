import asyncio
import logging
import os
from dataclasses import dataclass
from datetime import datetime
from logging import handlers
from typing import Dict, List

import feedparser
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes, filters

from rss_to_telegram.config import (
    TELEGRAM_TOKEN,
    TELEGRAM_CHAT_ID,
    RSS_FEED_URLS,
    TRUTH_SOCIAL_USERS,
    LOG_DIRECTORY,
    LOG_BACKUP_COUNT,
    LOG_LEVEL,
)
from rss_to_telegram.message_service import MessageService
from rss_to_telegram.sources.rss import RSSSource
from rss_to_telegram.sources.truth_social import TruthSocialSource
from rss_to_telegram.telegram_sender import TelegramSender

# Re-export legacy classes for backward compatibility with tests
from rss_to_telegram.legacy import FeedBot, FeedEntry, FeedEntryStorage, FeedsScrapper


@dataclass
class FeedEntry:
    id: str
    link: str
    published: str
    title: str
    author: str
    # summary: str

    def to_string(self):
        return f"Id: {self.id}\nLink: {self.link}\nPublished: {self.published}\nTitle: {self.title}\nAuthor: {self.author}"  # \nSummary: {self.summary}"


class FeedEntryStorage:
    def __init__(self) -> None:
        self._logger = logging.getLogger(FeedEntryStorage.__name__)
        self._storage: Dict[str, FeedEntry] = {}

    def update_last_entry(self, feed_url: str, entry: FeedEntry) -> None:
        self._logger.debug("Updating last entry: %s %s", feed_url, entry)
        self._storage[feed_url] = entry

    def get_last_entry(self, feed_url: str) -> FeedEntry | None:
        self._logger.debug("Getting last entry: %s", feed_url)
        return self._storage.get(feed_url)


class FeedsScrapper:
    def __init__(self, feeds: List[str]) -> None:
        self._logger = logging.getLogger(FeedsScrapper.__name__)
        self._feeds: List[str] = feeds

    def get_latest_entry(self, feed_url: str) -> FeedEntry | None:
        self._logger.debug("Getting latest entry: %s", feed_url)
        feed = feedparser.parse(feed_url)
        entry = None
        if feed.entries:
            last_entry = feed.entries[0]
            entry = FeedEntry(
                id=last_entry.id,
                link=last_entry.link,
                published=last_entry.published,
                title=last_entry.title,
                author=last_entry.author,
                # summary=last_entry.summary,
            )
            self._logger.debug("Parsed last entry: %s", entry)
        else:
            self._logger.debug("No entries parsed")
        return entry

    def get_latest_entries(self) -> Dict[str, FeedEntry]:
        self._logger.debug("Getting latest entries")
        return {feed: self.get_latest_entry(feed) for feed in self._feeds}


class TelegramBot:
    def __init__(self, token: str, chat_id: int):
        self._logger = logging.getLogger(self.__class__.__name__)
        self._token = token
        self._chat_id = chat_id
        self._application = None
        self._message_service = MessageService()
        self._telegram_sender = TelegramSender(token=token, chat_id=chat_id)
    
    def register_sources(self, rss_feed_urls=None, truth_social_users=None):
        """Register message sources.
        
        Args:
            rss_feed_urls: List of RSS feed URLs to follow.
            truth_social_users: List of Truth Social usernames to follow.
        """
        # Register RSS feeds
        if rss_feed_urls:
            self._logger.info(f"Setting up RSS source with {len(rss_feed_urls)} feeds")
            rss_source = RSSSource(feed_urls=rss_feed_urls, poll_interval=97)  # Use a prime number
            self._message_service.register_source(rss_source)
        
        # Register Truth Social users
        if truth_social_users:
            for username in truth_social_users:
                self._logger.info(f"Setting up Truth Social source for user: {username}")
                ts_source = TruthSocialSource(username=username, poll_interval=60)
                self._message_service.register_source(ts_source)
        
        # Register the Telegram sender
        self._message_service.register_sender(self._telegram_sender)
    
    async def start(self, update, context):
        """Start command handler."""
        self._logger.info("Starting bot")
        try:
            await context.bot.send_message(
                chat_id=update.effective_chat.id,
                text="Starting to monitor sources and send updates."
            )
            
            # Start the message service
            self._message_service.start()
        except Exception as e:
            error_msg = f"Error starting bot: {repr(e)}"
            self._logger.error(error_msg)
            await context.bot.send_message(
                chat_id=update.effective_chat.id,
                text=error_msg
            )
    
    async def stop(self, update, context):
        """Stop command handler."""
        self._logger.info("Stopping bot")
        try:
            # Stop the message service
            self._message_service.stop()
            
            await context.bot.send_message(
                chat_id=update.effective_chat.id,
                text="Stopped monitoring sources."
            )
        except Exception as e:
            error_msg = f"Error stopping bot: {repr(e)}"
            self._logger.error(error_msg)
            await context.bot.send_message(
                chat_id=update.effective_chat.id,
                text=error_msg
            )
    
    def run(self):
        """Run the bot."""
        self._logger.info("Starting Telegram bot")
        self._application = ApplicationBuilder().token(self._token).build()
        
        # Add command handlers
        start_handler = CommandHandler("start", self.start, filters.User(user_id=self._chat_id))
        self._application.add_handler(start_handler)
        
        stop_handler = CommandHandler("stop", self.stop, filters.User(user_id=self._chat_id))
        self._application.add_handler(stop_handler)
        
        # Start polling
        self._application.run_polling()


def setup_logging():
    os.makedirs(LOG_DIRECTORY, exist_ok=True)
    now_str = datetime.now().strftime("%Y%m%dT%H%M%S")
    LOG_FILE_PATH = f"{LOG_DIRECTORY}/rss_to_telegram_bot__{now_str}.log"
    handler = handlers.TimedRotatingFileHandler(
        LOG_FILE_PATH, when="midnight", backupCount=LOG_BACKUP_COUNT
    )
    logging.basicConfig(
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        level=getattr(logging, LOG_LEVEL),
        handlers=[handler],
    )


def main():
    setup_logging()
    
    # Set up the bot
    bot = TelegramBot(token=TELEGRAM_TOKEN, chat_id=TELEGRAM_CHAT_ID)
    bot.register_sources(
        rss_feed_urls=RSS_FEED_URLS,
        truth_social_users=TRUTH_SOCIAL_USERS
    )
    
    # Run the bot
    bot.run()


if __name__ == "__main__":
    main()

# TODO test running module `python -m ...`
# TODO test installing here with a venv
# TODO test installing in diru with a venv
