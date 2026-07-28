import os
import sys
from datetime import datetime

# Setup path so it can import backend modules correctly when run as script
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.chromadb_config import chroma_config

def setup_default_collections():
    """Create default collections for the isalmu platform."""
    client = chroma_config.get_client()
    
    collections_config = [
        {
            "name": "tarjih_hpt_v1",
            "metadata": {
                "source": "Tarjih Muhammadiyah",
                "description": "Himpunan Putusan Tarjih Jilid 1-3",
                "version": "1.0",
                "created_at": datetime.now().isoformat()
            }
        },
        {
            "name": "khgt_v1",
            "metadata": {
                "source": "KHGT",
                "description": "Keputusan Himpunan Ulama Tarjih (2020-2023)",
                "version": "1.0",
                "created_at": datetime.now().isoformat()
            }
        },
        {
            "name": "articles_v1",
            "metadata": {
                "source": "External Articles",
                "description": "Artikel & makalah studi keislaman pilihan",
                "version": "1.0",
                "created_at": datetime.now().isoformat()
            }
        }
    ]
    
    print("🚀 Initializing default ChromaDB collections...")
    for config in collections_config:
        try:
            collection = client.get_or_create_collection(
                name=config["name"],
                metadata=config["metadata"]
            )
            print(f"✅ Collection created or loaded: {config['name']} (Count: {collection.count()})")
        except Exception as e:
            print(f"❌ Error creating collection {config['name']}: {e}")

if __name__ == "__main__":
    setup_default_collections()
    print("🎉 ChromaDB collections setup finished successfully.")
