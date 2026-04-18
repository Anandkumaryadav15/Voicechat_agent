import json
from langchain_community.chat_message_histories import RedisChatMessageHistory
from app.core.config import settings
from app.core.logger import logger

class MemoryService:
    def __init__(self):
        self.redis_url = settings.redis_url
        logger.info(f"Initialized MemoryService with Redis at {self.redis_url}")

    def get_session_history(self, session_id: str) -> RedisChatMessageHistory:
        """
        Retrieves or creates a chat history for a specific session ID using Redis.
        """
        try:
            return RedisChatMessageHistory(
                session_id=session_id,
                url=self.redis_url
            )
        except Exception as e:
            logger.error(f"Failed to connect to Redis memory: {e}")
            raise e

    def clear_session(self, session_id: str):
        history = self.get_session_history(session_id)
        history.clear()
        logger.info(f"Cleared session history for: {session_id}")
