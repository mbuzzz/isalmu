import sys
import os

# SQLite3 override for older system versions required by ChromaDB
try:
    import sqlite3
    if sqlite3.sqlite_version_info < (3, 35, 0):
        __import__('pysqlite3')
        sys.modules['sqlite3'] = sys.modules.pop('pysqlite3')
except (ImportError, KeyError):
    pass

import chromadb
from chromadb.config import Settings


class ChromaDBConfig:
    def __init__(self):
        # Persistent storage directory
        self.persist_directory = os.getenv(
            "CHROMADB_PERSIST_DIR",
            "./chroma_data"
        )
        os.makedirs(self.persist_directory, exist_ok=True)
        
        # Initialize persistent client
        self.client = chromadb.PersistentClient(path=self.persist_directory)
        
    def get_client(self):
        return self.client
    
    def get_or_create_collection(self, name: str, metadata: dict = None):
        """Get or create collection with metadata"""
        return self.client.get_or_create_collection(
            name=name,
            metadata=metadata or {
                "created_at": "2026-01-15",
                "version": 1
            }
        )
    
    def list_collections(self):
        """List all collections"""
        return self.client.list_collections()
    
    def delete_collection(self, name: str):
        """Delete collection"""
        try:
            self.client.delete_collection(name=name)
            return True
        except Exception:
            return False

# Global instance
chroma_config = ChromaDBConfig()
