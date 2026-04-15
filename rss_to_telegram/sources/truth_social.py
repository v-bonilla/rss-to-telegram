import logging
from typing import List, Optional
from datetime import datetime, timedelta

import os
from truthbrush import Api

from rss_to_telegram.config import (
    TRUTH_SOCIAL_POLL_INTERVAL, 
    TRUTH_SOCIAL_LOOKBACK_SECONDS,
    TRUTHSOCIAL_USERNAME,
    TRUTHSOCIAL_PASSWORD
)
from rss_to_telegram.models import Message
from rss_to_telegram.sources.base import MessageSource


class TruthSocialSource(MessageSource):
    """Source for Truth Social posts."""
    
    def __init__(self, username: str, poll_interval: int = TRUTH_SOCIAL_POLL_INTERVAL):
        """Initialize a Truth Social source.
        
        Args:
            username: Truth Social username to follow.
            poll_interval: How often to poll in seconds.
        """
        super().__init__(poll_interval)
        self._logger = logging.getLogger(self.__class__.__name__)
        self._username = username
        self._last_post_id: Optional[str] = None
        
        # Initialize the API with credentials from config
        self._client = Api(
            username=TRUTHSOCIAL_USERNAME,
            password=TRUTHSOCIAL_PASSWORD
        )
    
    async def get_latest_posts(self) -> List[Message]:
        """Get the latest posts from the Truth Social user.
        
        Returns:
            A list of Message objects from Truth Social.
        """
        try:
            self._logger.debug(f"Fetching posts for Truth Social user: {self._username}")
            # Use lookup to find user by username
            user_info = self._client.lookup(user_handle=self._username)
            if not user_info:
                self._logger.error(f"User {self._username} not found on Truth Social")
                return []
                
            # Get posts using pull_statuses with seconds-based lookback
            posts = self._client.pull_statuses(
                account_id=user_info.id, 
                created_after=datetime.now() - timedelta(seconds=TRUTH_SOCIAL_LOOKBACK_SECONDS)
            )
            
            messages = []
            for post in posts:
                message = Message(
                    id=post.id,
                    link=f"https://truthsocial.com/users/{self._username}/statuses/{post.id}",
                    published=post.created_at,
                    title="",  # Truth Social posts don't have titles
                    author=f"{user_info.display_name} (@{self._username})",
                    content=post.content
                )
                messages.append(message)
            
            return messages
        except Exception as e:
            self._logger.error(f"Error fetching Truth Social posts for {self._username}: {e}")
            return []
    
    async def poll(self) -> List[Message]:
        """Poll Truth Social for new posts.
        
        Returns:
            A list of new Message objects since the last poll.
        """
        messages = await self.get_latest_posts()
        new_messages = []
        
        if not messages:
            return []
        
        # If we haven't seen any posts yet, set the most recent one as the last post
        # and don't send any messages (this prevents spamming on first run)
        if self._last_post_id is None:
            if messages:
                self._last_post_id = messages[0].id
            return []
        
        # Find posts newer than the last one we've seen
        for message in messages:
            if message.id == self._last_post_id:
                break
            new_messages.append(message)
        
        # Update the last post ID if we found new posts
        if new_messages:
            self._last_post_id = new_messages[0].id
            self._logger.info(f"Found {len(new_messages)} new Truth Social posts from {self._username}")
        
        return new_messages 