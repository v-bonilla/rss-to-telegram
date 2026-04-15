"""Legacy module to maintain backward compatibility with old tests."""

import logging
from dataclasses import dataclass
from typing import Dict, List, Optional

import feedparser

from rss_to_telegram.models import Message


@dataclass
class FeedEntry:
    id: str
    link: str
    published: str
    title: str
    author: str
    summary: str = ""  # Add summary field with a default empty string value

    def to_string(self):
        return f"Id: {self.id}\nLink: {self.link}\nPublished: {self.published}\nTitle: {self.title}\nAuthor: {self.author}"  # \nSummary: {self.summary}"
    
    def to_message(self) -> Message:
        """Convert to new Message type."""
        return Message(
            id=self.id,
            link=self.link,
            published=self.published,
            title=self.title,
            author=self.author,
            content=self.summary
        )


class FeedEntryStorage:
    def __init__(self) -> None:
        self._logger = logging.getLogger(self.__class__.__name__)
        self._storage: Dict[str, FeedEntry] = {}

    def update_last_entry(self, feed_url: str, entry: FeedEntry) -> None:
        self._logger.debug("Updating last entry: %s %s", feed_url, entry)
        self._storage[feed_url] = entry

    def get_last_entry(self, feed_url: str) -> Optional[FeedEntry]:
        self._logger.debug("Getting last entry: %s", feed_url)
        return self._storage.get(feed_url)


class FeedsScrapper:
    def __init__(self, feeds: List[str]) -> None:
        self._logger = logging.getLogger(self.__class__.__name__)
        self._feeds: List[str] = feeds

    def get_latest_entry(self, feed_url: str) -> Optional[FeedEntry]:
        self._logger.debug("Getting latest entry: %s", feed_url)
        try:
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
                    summary=getattr(last_entry, 'summary', '')
                )
                self._logger.debug("Parsed last entry: %s", entry)
            else:
                self._logger.debug("No entries parsed")
            return entry
        except Exception as e:
            self._logger.error(f"Error getting latest entry from {feed_url}: {e}")
            return None

    def get_latest_entries(self) -> Dict[str, FeedEntry]:
        self._logger.debug("Getting latest entries")
        return {feed: self.get_latest_entry(feed) for feed in self._feeds}


class FeedBot:
    """Legacy FeedBot class for backward compatibility with tests."""
    
    def __init__(self, feeds_scrapper: FeedsScrapper, feed_storage: FeedEntryStorage):
        self._logger = logging.getLogger(self.__class__.__name__)
        self._chat_id = None
        self._interval_sec = 97  # prime number
        self._feeds_scrapper = feeds_scrapper
        self._feed_storage = feed_storage
        
    def is_entry_new(self, feed_url: str, entry: FeedEntry) -> bool:
        self._logger.debug("Checking if entry is new: %s %s", feed_url, entry)
        last_entry = self._feed_storage.get_last_entry(feed_url)
        self._logger.debug("Last entry: %s", last_entry)
        if last_entry:
            return last_entry != entry
        return True
        
    async def _send_message(self, context, text: str) -> None:
        self._logger.debug("Sending message: %s", text)
        if hasattr(context, 'bot') and self._chat_id:
            await context.bot.send_message(chat_id=self._chat_id, text=text)
    
    async def _pull_feeds_and_notify(self, context) -> None:
        self._logger.debug("Pulling feeds")
        entries_by_feed = self._feeds_scrapper.get_latest_entries()
        self._logger.debug("Processing pulled feeds. Got %s entries", len(entries_by_feed))
        for feed, entry in entries_by_feed.items():
            self._logger.debug("Processing feed: %s, entry: %s", feed, entry)
            if entry is not None and self.is_entry_new(feed, entry):
                self._feed_storage.update_last_entry(feed, entry)
                text: str = entry.to_string()
                await self._send_message(context, text)
    
    async def pull_feeds_and_notify(self, context) -> None:
        try:
            self._logger.debug("Pulling feeds and notify")
            if not self._chat_id:
                logging.error("Chat id not set")
                return
            await self._pull_feeds_and_notify(context)
        except Exception as e:
            error_msg = f"Error pulling feeds: {repr(e)}"
            self._logger.error(error_msg)
            await self._send_message(context, error_msg)
    
    async def start(self, update, context) -> None:
        self._logger.debug("Starting bot")
        self._chat_id = getattr(update.effective_chat, 'id', None)
        await self._send_message(
            context,
            f"Starting to pull feeds every {self._interval_sec} seconds.\nThese are the last entries:",
        )
        await self._pull_feeds_and_notify(context)
        self._logger.debug("Setting up repeating job every %s seconds", self._interval_sec)
        if hasattr(context, 'application') and hasattr(context.application, 'job_queue'):
            context.application.job_queue.run_repeating(
                self.pull_feeds_and_notify, interval=self._interval_sec
            )
    
    async def stop(self, update, context) -> None:
        self._logger.debug("Stopping bot")
        if hasattr(context, 'application') and hasattr(context.application, 'job_queue'):
            await context.application.job_queue.stop()
        await self._send_message(context, "Stopped to pull feeds") 