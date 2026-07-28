from fastapi import APIRouter
from core.chromadb_config import chroma_config
from core.redis_config import redis_client

router = APIRouter(tags=["health"])

@router.get("/health")
async def health_check():
    # Check ChromaDB connectivity
    chroma_ok = False
    try:
        chroma_config.list_collections()
        chroma_ok = True
    except Exception:
        pass
        
    # Check Redis connectivity
    redis_ok = False
    try:
        redis_client.ping()
        redis_ok = True
    except Exception:
        pass
        
    return {
        "status": "healthy" if (chroma_ok and redis_ok) else "degraded",
        "services": {
            "backend": "healthy",
            "chromadb": "healthy" if chroma_ok else "unreachable",
            "redis": "healthy" if redis_ok else "unreachable"
        }
    }
