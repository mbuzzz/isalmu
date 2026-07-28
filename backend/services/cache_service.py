import hashlib
import logging
from core.redis_config import redis_client

logger = logging.getLogger(__name__)

class CacheService:
    def __init__(self):
        self.client = redis_client
        self.default_ttl = 7 * 24 * 3600  # 7 days in seconds

    def build_cache_key(self, query: str, persona: str, intent: str, corpus_version: str = "1.0") -> str:
        """Create a unique cache key based on query details and configuration versions."""
        raw_key = f"{query.strip().lower()}:{persona}:{intent}:{corpus_version}"
        hashed = hashlib.md5(raw_key.encode("utf-8")).hexdigest()
        return f"isalmu:chat:{hashed}"

    async def get(self, key: str) -> str:
        """Get value from cache."""
        try:
            val = self.client.get(key)
            if val:
                logger.info(f"⚡ Cache HIT for key: {key}")
            return val
        except Exception as e:
            logger.warning(f"Error reading from Redis cache: {e}")
            return None

    async def set(self, key: str, value: str, ttl: int = None) -> bool:
        """Set value in cache with TTL."""
        if ttl is None:
            ttl = self.default_ttl
        try:
            self.client.set(key, value, ex=ttl)
            logger.info(f"💾 Cached data under key: {key} (TTL: {ttl})")
            return True
        except Exception as e:
            logger.warning(f"Error writing to Redis cache: {e}")
            return False

    async def delete(self, key: str) -> bool:
        """Delete value from cache."""
        try:
            self.client.delete(key)
            return True
        except Exception as e:
            logger.warning(f"Error deleting key from Redis cache: {e}")
            return False
