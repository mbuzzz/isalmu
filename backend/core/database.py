import os
import logging
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

logger = logging.getLogger(__name__)

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./isalmu.db")

# Create engine
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
)

# Session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for models
Base = declarative_base()

def get_db():
    """Dependency for getting database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def init_db():
    """Initialize database tables and create seed data."""
    from models.user import User  # noqa: F401
    Base.metadata.create_all(bind=engine)
    logger.info("✅ Database tables initialized")
    
    # Create seed user
    db = SessionLocal()
    try:
        from core.security import get_password_hash
        admin = db.query(User).filter(User.email == 'admin@isalmu.com').first()
        if not admin:
            admin = User(
                email='admin@isalmu.com',
                username='admin',
                hashed_password=get_password_hash('admin123'),
                role='admin'
            )
            db.add(admin)
            db.commit()
            logger.info("✅ Seed user created: admin@isalmu.com / admin123")
    except Exception as e:
        logger.error(f"Failed to create seed user: {e}")
    finally:
        db.close()
