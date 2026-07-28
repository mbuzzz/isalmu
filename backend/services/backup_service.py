import os
import shutil
import logging
from datetime import datetime
from apscheduler.schedulers.background import BackgroundScheduler

logger = logging.getLogger(__name__)

def backup_chromadb_task():
    """Backup ChromaDB persistent database directory."""
    persist_dir = os.getenv("CHROMADB_PERSIST_DIR", "./chroma_data")
    backup_dir = "./backups"
    
    if not os.path.exists(persist_dir):
        logger.warning(f"ChromaDB persist directory {persist_dir} does not exist. Skipping backup.")
        return
        
    try:
        os.makedirs(backup_dir, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_path = f"{backup_dir}/chromadb_backup_{timestamp}"
        
        # Zip the directory
        shutil.make_archive(backup_path, 'zip', persist_dir)
        logger.info(f"💾 ChromaDB backup saved successfully to {backup_path}.zip")
    except Exception as e:
        logger.error(f"Failed to create ChromaDB backup: {e}")

# Initialize Background Scheduler
scheduler = BackgroundScheduler()

# Daily backup job schedule if enabled
backup_enabled = os.getenv("BACKUP_ENABLED", "true").lower() == "true"
if backup_enabled:
    # Default 2:00 AM daily
    scheduler.add_job(backup_chromadb_task, 'cron', hour=2, minute=0)
