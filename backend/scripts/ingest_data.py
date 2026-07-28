import os
import sys
import argparse
import time
from pathlib import Path
from dotenv import load_dotenv

# Add parent dir to path to import backend modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
load_dotenv()

from core.chromadb_config import chroma_config
from services.chromadb_service import LocalEmbedder
from routers.admin import chunk_text_helper
import logging

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(message)s")
logger = logging.getLogger("TrainingScript")

def extract_text_from_pdf(file_path):
    try:
        from pypdf import PdfReader
        reader = PdfReader(file_path)
        text = []
        for page in reader.pages:
            t = page.extract_text()
            if t: text.append(t)
        return "\n".join(text)
    except ImportError:
        logger.error("pypdf tidak terinstall. Jalankan: pip install pypdf")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Gagal membaca PDF {file_path}: {e}")
        return ""

def process_and_index_file(file_path, collection_name="tarjih_hpt_v1"):
    path = Path(file_path)
    if not path.exists():
        logger.error(f"File tidak ditemukan: {file_path}")
        return False

    title = path.stem
    ext = path.suffix.lower()
    
    logger.info(f"🔄 Membaca dan mengekstrak {title}{ext} ...")
    if ext == ".pdf":
        text_content = extract_text_from_pdf(file_path)
    elif ext in [".txt", ".md"]:
        with open(file_path, "r", encoding="utf-8") as f:
            text_content = f.read()
    else:
        logger.warning(f"Format {ext} belum didukung. Skip file {file_path}.")
        return False
        
    if not text_content.strip():
        logger.warning(f"File {file_path} kosong atau tidak ada teks yang bisa dibaca.")
        return False

    chunk_size = 1000  # Sedikit diperbesar agar konteks NotebookLM style lebih kuat
    overlap = 200
    chunks = chunk_text_helper(text_content, chunk_size, overlap)
    total_chunks = len(chunks)
    
    logger.info(f"✂️  Teks dipecah menjadi {total_chunks} bagian (chunks). Mulai embedding...")
    
    client = chroma_config.get_client()
    embedder = LocalEmbedder()
    collection = client.get_or_create_collection(name=collection_name, embedding_function=embedder.ef)
    
    base_id = title.replace(" ", "_").lower()[:20]
    
    # Process in batches to prevent payload too large or complete failure
    batch_size = 50
    total_success = 0
    
    for i in range(0, total_chunks, batch_size):
        batch_chunks = chunks[i:i+batch_size]
        
        ids = []
        documents = []
        metadatas = []
        
        for j, chunk in enumerate(batch_chunks):
            chunk_idx = i + j
            chunk_id = f"{base_id}_c{chunk_idx}"
            ids.append(chunk_id)
            documents.append(chunk)
            metadatas.append({
                "id": chunk_id,
                "source_type": "Training_Data",
                "source_name": title,
                "category_rules": True,
                "category_critical": True
            })

        if ids:
            for attempt in range(3):
                try:
                    # Kita tidak perlu passing `embeddings=` lagi, ChromaDB + ef yang akan menangani
                    collection.add(
                        ids=ids,
                        metadatas=metadatas,
                        documents=documents
                    )
                    total_success += len(ids)
                    logger.info(f"  - Progress: {min(i+batch_size, total_chunks)}/{total_chunks} chunks tersimpan.")
                    break
                except Exception as e:
                    logger.warning(f"Gagal menyimpan ke ChromaDB, mencoba lagi... ({e})")
                    time.sleep(3)

    logger.info(f"✅ Selesai! {total_success} chunks dari {title} berhasil diserap oleh AI.")
    return total_success > 0

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Isalmu Training Data Ingestion")
    parser.add_argument("folder", help="Folder berisi data training (.pdf, .txt, .md)")
    args = parser.parse_args()
    
    folder_path = Path(args.folder)
    if not folder_path.exists() or not folder_path.is_dir():
        logger.error(f"Folder tidak valid: {args.folder}")
        sys.exit(1)
        
    logger.info(f"🔍 Mencari file di: {args.folder}")
    files = []
    for ext in ["*.pdf", "*.txt", "*.md"]:
        files.extend(list(folder_path.rglob(ext)))
        
    if not files:
        logger.warning(f"Tidak ada file training di {args.folder}")
        sys.exit(0)
        
    success = 0
    for f in files:
        if process_and_index_file(str(f)):
            success += 1
            
    logger.info(f"🏁 Proses Selesai! Berhasil mentraining {success} dari {len(files)} file.")
