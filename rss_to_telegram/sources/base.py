from abc import ABC, abstractmethod
from typing import List

from rss_to_telegram.models import Message


class MessageSource(ABC):
    """Base class for all message sources."""
    
    def __init__(self, poll_interval: int = 60):
        """Initialize a message source.
        
        Args:
            poll_interval: How often to poll this source in seconds.
        """
        self.poll_interval = poll_interval
    
    @abstractmethod
    async def get_latest_posts(self) -> List[Message]:
        """Get the latest posts from this source.
        
        Returns:
            A list of Message objects.
        """
        pass
    
    async def poll(self) -> List[Message]:
        """Poll this source for new messages.
        
        This method should be called periodically by the MessageService.
        It should return only new messages since the last poll.
        
        Returns:
            A list of new Message objects.
        """
        messages = await self.get_latest_posts()
        return messages 