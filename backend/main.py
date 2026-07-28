import os
import logging
from contextlib import asynccontextmanager
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware

from routers import chat, admin, health, auth, openai_bridge, history, dataset
from core.chromadb_config import chroma_config
from core.redis_config import redis_client
from core.database import init_db
from services.backup_service import scheduler

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Lifespan event managers
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("🚀 Starting isalmu.com backend service")
    logger.info(f"Environment status: {os.getenv('ENV', 'development')}")
    
    # Initialize database
    try:
        init_db()
        logger.info("✅ Database initialized successfully")
    except Exception as e:
        logger.error(f"Database initialization failed: {e}")
        
    # Initialize ChromaDB configuration
    try:
        collections = chroma_config.list_collections()
        logger.info(f"ChromaDB collections loaded: {[c.name for c in collections]}")
    except Exception as e:
        logger.error(f"Failed to load collections from ChromaDB: {e}")
        
    # Start background scheduler task manager
    try:
        scheduler.start()
        logger.info("✅ Daily backup scheduler started successfully")
    except Exception as e:
        logger.error(f"Scheduler failure: {e}")
        
    yield
    
    # Shutdown
    logger.info("🛑 Shutting down isalmu.com backend service")
    try:
        scheduler.shutdown()
        logger.info("✅ Daily backup scheduler shut down successfully")
    except Exception:
        pass

# Create FastAPI Instance
app = FastAPI(
    title="isalmu.com API",
    description="Islamic Study AI RAG engine platform backed by ChromaDB & 9router LLM.",
    version="1.0.0",
    lifespan=lifespan
)

# CORS Middlewares configuration
allowed_origins = os.getenv("ALLOWED_ORIGINS", "http://localhost:3000,http://localhost:5173").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Trusted Host Middleware
allowed_hosts = os.getenv("ALLOWED_HOSTS", "localhost,127.0.0.1").split(",")
app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=allowed_hosts
)

# Include Routers
app.include_router(health.router)
app.include_router(auth.router)
app.include_router(chat.router)
app.include_router(history.router)
app.include_router(admin.router)
app.include_router(openai_bridge.router)
app.include_router(dataset.router)

# Base directory index path
@app.get("/")
async def root():
    return {
        "name": "isalmu.com API Service",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }

if __name__ == "__main__":
    import uvicorn
    # Start server process
    port = int(os.getenv("PORT", 8000))
    reload_mode = os.getenv("ENV", "development") == "development"
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=port,
        reload=reload_mode
    )
