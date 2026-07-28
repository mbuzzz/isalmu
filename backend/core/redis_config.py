import os
import logging
import redis

logger = logging.getLogger(__name__)

class MockRedis:
    """Mock Redis client in case Redis server is not reachable or not configured."""
    def __init__(self):
        self.store = {}
        logger.info("⚠️ Using Mock Redis Cache in-memory store")

    def get(self, key):
        return self.store.get(key)

    def set(self, key, value, ex=None):
        self.store[key] = value
        # Simple print representation for debug
        return True

    def delete(self, key):
        if key in self.store:
            del self.store[key]
            return True
        return False

    def ping(self):
        return True

# Initialize Redis client
redis_url = os.getenv("UPSTASH_REDIS_URL") or os.getenv("REDIS_URL", "redis://localhost:6379")

try:
    if redis_url:
        redis_client = redis.Redis.from_url(redis_url, decode_responses=True)
        # Check connection
        redis_client.ping()
        logger.info(f"🔌 Connected to Redis at {redis_url}")
    else:
        redis_client = MockRedis()
except Exception as e:
    logger.warning(f"❌ Failed to connect to Redis ({e}). Falling back to MockRedis.")
    redis_client = MockRedis()
