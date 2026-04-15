import asyncio
import logging
from typing import List, Dict, Any

from rss_to_telegram.config import MESSAGE_SERVICE_SLEEP_INTERVAL
from rss_to_telegram.sources.base import MessageSource


class MessageService:
    """Service that polls message sources and sends to message senders."""
    
    def __init__(self):
        """Initialize a message service."""
        self._logger = logging.getLogger(self.__class__.__name__)
        self._sources: List[MessageSource] = []
        self._senders: List[Any] = []  # Any object with send_message method
        self._running = False
        self._task = None
    
    def register_source(self, source: MessageSource):
        """Register a message source.
        
        Args:
            source: The source to register.
        """
        self._logger.debug(f"Registering source: {source.__class__.__name__}")
        self._sources.append(source)
    
    def register_sender(self, sender: Any):
        """Register a message sender.
        
        Args:
            sender: Any object with an async send_message method.
        """
        self._logger.debug(f"Registering sender: {sender.__class__.__name__}")
        self._senders.append(sender)
    
    async def _poll_sources(self):
        """Poll all sources and send new messages to all senders."""
        for source in self._sources:
            try:
                self._logger.debug(f"Polling source: {source.__class__.__name__}")
                messages = await source.poll()
                
                if not messages:
                    continue
                
                self._logger.info(f"Found {len(messages)} new messages from {source.__class__.__name__}")
                
                for message in messages:
                    for sender in self._senders:
                        await sender.send_message(message)
            except Exception as e:
                self._logger.error(f"Error polling source {source.__class__.__name__}: {e}")
    
    async def _run_service(self):
        """Run the service, polling sources at their specified intervals."""
        # Track the last poll time for each source
        last_poll_times: Dict[MessageSource, float] = {}
        
        while self._running:
            current_time = asyncio.get_event_loop().time()
            
            for source in self._sources:
                # If this is the first poll or enough time has passed since the last poll
                if (source not in last_poll_times or
                        current_time - last_poll_times[source] >= source.poll_interval):
                    try:
                        await self._poll_sources()
                        last_poll_times[source] = current_time
                    except Exception as e:
                        self._logger.error(f"Error in polling loop: {e}")
            
            # Sleep for a short time to avoid CPU spinning
            await asyncio.sleep(MESSAGE_SERVICE_SLEEP_INTERVAL)
    
    def start(self):
        """Start the service."""
        if self._running:
            self._logger.warning("Service is already running")
            return
        
        self._logger.info("Starting message service")
        self._running = True
        self._task = asyncio.create_task(self._run_service())
    
    def stop(self):
        """Stop the service."""
        if not self._running:
            self._logger.warning("Service is not running")
            return
        
        self._logger.info("Stopping message service")
        self._running = False
        if self._task:
            self._task.cancel() 