import asyncio
import logging
from typing import List, Set

import feedparser

from rss_to_telegram.config import RSS_POLL_INTERVAL
from rss_to_telegram.models import Message
from rss_to_telegram.sources.base import MessageSource


class RSSSource(MessageSource):
    """Source for RSS feeds."""
    
    def __init__(self, feed_urls: List[str], poll_interval: int = RSS_POLL_INTERVAL):
        """Initialize an RSS source.
        
        Args:
            feed_urls: List of RSS feed URLs to poll.
            poll_interval: How often to poll these feeds in seconds.
        """
        super().__init__(poll_interval)
        self._logger = logging.getLogger(self.__class__.__name__)
        self._feed_urls = feed_urls
        self._processed_entries: Set[str] = set()
    
    async def get_latest_posts(self) -> List[Message]:
        """Get the latest posts from all feeds.
        
        Returns:
            A list of Message objects from all feeds.
        """
        all_messages = []
        
        for feed_url in self._feed_urls:
            try:
                self._logger.debug(f"Fetching feed: {feed_url}")
                feed = feedparser.parse(feed_url)
                
                if not feed.entries:
                    self._logger.debug(f"No entries found in feed: {feed_url}")
                    continue
                
                for entry in feed.entries:
                    message = Message(
                        id=entry.id,
                        link=entry.link,
                        published=entry.get('published', ''),
                        title=entry.get('title', ''),
                        author=entry.get('author', ''),
                        content=entry.get('summary', '')
                    )
                    all_messages.append(message)
            except Exception as e:
                self._logger.error(f"Error fetching feed {feed_url}: {e}")
        
        return all_messages
    
    async def poll(self) -> List[Message]:
        """Poll all feeds for new posts.
        
        Returns:
            A list of new Message objects since the last poll.
        """
        all_messages = await self.get_latest_posts()
        new_messages = []
        
        for message in all_messages:
            if message.id not in self._processed_entries:
                new_messages.append(message)
                self._processed_entries.add(message.id)
        
        if new_messages:
            self._logger.info(f"Found {len(new_messages)} new messages across {len(self._feed_urls)} feeds")
        
        return new_messages 