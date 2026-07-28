import uuid
import logging
from typing import List, Optional
from fastapi import APIRouter, UploadFile, File, Form, Depends, HTTPException, BackgroundTasks
from pydantic import BaseModel

from models.schemas import DebugQueryRequest, ManualTextUpload, CollectionCreateRequest, AnalyticsResponse, UserResponse, AdminUserCreateRequest, AdminUserUpdateRequest
from models.user import User, Chat, Message
from routers.auth import get_current_admin, get_password_hash
from core.database import get_db
from sqlalchemy.orm import Session
from sqlalchemy import func
from core.chromadb_config import chroma_config
from services.chromadb_service import ChromaDBRetriever, LocalEmbedder
from services.query_processor import QueryProcessor

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1/admin", tags=["admin"])

# Global job status store
indexing_jobs = {}

def map_categories_to_meta(categories: list) -> dict:
    """Map category list to individual boolean metadata flags for ChromaDB."""
    return {
        "category_casual": "Casual Chat" in categories,
        "category_rules": "Life & Rules" in categories,
        "category_ethics": "Mindset & Ethics" in categories,
        "category_insight": "Deep Insight" in categories,
        "category_critical": "Critical Thinking" in categories
    }


def chunk_text_helper(text: str, chunk_size: int, overlap: int) -> List[str]:
    """Helper to split document text into overlapping chunks."""
    chunks = []
    if not text:
        return chunks
    
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start += (chunk_size - overlap)
        
        # Guard against zero/negative increments
        if chunk_size <= overlap:
            break
            
    return chunks

def process_and_index_document_bg(
    job_id: str,
    text_content: str,
    collection_name: str,
    doc_title: str,
    metadata_base: dict,
    chunk_size: int,
    overlap: int
):
    """Background task to split, embed, and upload chunks to ChromaDB."""
    try:
        indexing_jobs[job_id] = {
            "job_id": job_id,
            "status": "processing",
            "progress": {"current": 0, "total": 0, "percentage": 0},
            "started_at": "now",
            "eta_seconds": 10
        }
        
        # 1. Chunking
        chunks = chunk_text_helper(text_content, chunk_size, overlap)
        total_chunks = len(chunks)
        indexing_jobs[job_id]["progress"]["total"] = total_chunks
        
        if total_chunks == 0:
            indexing_jobs[job_id]["status"] = "completed"
            return
            
        client = chroma_config.get_client()
        collection = client.get_or_create_collection(name=collection_name)
        embedder = LocalEmbedder()
        
        ids = []
        documents = []
        metadatas = []
        embeddings = []
        
        for idx, chunk in enumerate(chunks):
            chunk_id = f"{metadata_base.get('doc_id', str(uuid.uuid4()))}_chunk_{idx}"
            vector = embedder.embed_text(chunk, is_document=True)
            
            chunk_meta = metadata_base.copy()
            chunk_meta.update({
                "id": chunk_id,
                "chunk_index": idx,
                "chunk_length": len(chunk),
                "source_name": doc_title,
                "created_at": "2026-07-19T00:00:00Z"
            })
            
            ids.append(chunk_id)
            documents.append(chunk)
            metadatas.append(chunk_meta)
            embeddings.append(vector)
            
            # Batch upsert or progress update
            indexing_jobs[job_id]["progress"]["current"] = idx + 1
            indexing_jobs[job_id]["progress"]["percentage"] = int(((idx + 1) / total_chunks) * 100)
            
        # Write to ChromaDB
        # ChromaDB allows writing embeddings directly
        collection.add(
            ids=ids,
            embeddings=embeddings,
            metadatas=metadatas,
            documents=documents
        )
        
        indexing_jobs[job_id]["status"] = "completed"
        logger.info(f"✅ Indexed {total_chunks} chunks for doc: {doc_title}")
        
    except Exception as e:
        logger.error(f"Error in background indexing job {job_id}: {e}")
        indexing_jobs[job_id]["status"] = "failed"
        indexing_jobs[job_id]["message"] = str(e)

@router.get("/analytics", response_model=AnalyticsResponse)
async def get_analytics(
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Mendapatkan data statistik admin dashboard."""
    total_users = db.query(User).count()
    active_users = db.query(User).filter(User.is_active == True).count()
    total_chats = db.query(Chat).count()
    total_messages = db.query(Message).count()
    
    # Kumpulan persona chat stats
    persona_stats = db.query(Chat.persona, func.count(Chat.id)).group_by(Chat.persona).all()
    chats_by_persona = {p: c for p, c in persona_stats}
    
    recent_users = db.query(User).order_by(User.created_at.desc()).limit(5).all()
    recent_users_response = [UserResponse.model_validate(u) for u in recent_users]
    
    return AnalyticsResponse(
        total_users=total_users,
        active_users=active_users,
        total_chats=total_chats,
        total_messages=total_messages,
        chats_by_persona=chats_by_persona,
        recent_users=recent_users_response
    )

@router.get("/users", response_model=List[UserResponse])
async def get_all_users(
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """List semua user di sistem."""
    users = db.query(User).order_by(User.created_at.desc()).all()
    return users

@router.post("/users", response_model=UserResponse)
async def create_user(
    payload: AdminUserCreateRequest,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Buat user baru dari admin."""
    if db.query(User).filter(User.email == payload.email).first():
        raise HTTPException(status_code=400, detail="Email sudah digunakan")
    if db.query(User).filter(User.username == payload.username).first():
        raise HTTPException(status_code=400, detail="Username sudah digunakan")
        
    hashed_password = get_password_hash(payload.password)
    user = User(
        username=payload.username,
        email=payload.email,
        hashed_password=hashed_password,
        role=payload.role,
        is_active=payload.is_active
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

@router.put("/users/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: int,
    payload: AdminUserUpdateRequest,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Update user dari admin."""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User tidak ditemukan")
        
    if payload.username:
        if db.query(User).filter(User.username == payload.username, User.id != user_id).first():
            raise HTTPException(status_code=400, detail="Username sudah digunakan")
        user.username = payload.username
        
    if payload.email:
        if db.query(User).filter(User.email == payload.email, User.id != user_id).first():
            raise HTTPException(status_code=400, detail="Email sudah digunakan")
        user.email = payload.email
        
    if payload.password:
        user.hashed_password = get_password_hash(payload.password)
        
    if payload.role:
        user.role = payload.role
        
    if payload.is_active is not None:
        user.is_active = payload.is_active
        
    db.commit()
    db.refresh(user)
    return user

@router.delete("/users/{user_id}")
async def delete_user(
    user_id: int,
    current_user: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Hapus user dari admin."""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User tidak ditemukan")
        
    if user.id == current_user.id:
        raise HTTPException(status_code=400, detail="Tidak dapat menghapus diri sendiri")
        
    db.delete(user)
    db.commit()
    return {"status": "success", "message": "User berhasil dihapus"}

@router.post("/index/upload-pdf")
async def upload_pdf(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    title: str = Form(...),
    collection: str = Form("tarjih_hpt_v1"),
    jilid: Optional[str] = Form(None),
    page: Optional[int] = Form(None),
    source_url: Optional[str] = Form(None),
    chunk_size: int = Form(600),
    overlap: int = Form(100),
    category_mapping: Optional[str] = Form(None),
    current_user: User = Depends(get_current_admin)
):
    """Index chunks of text from uploaded PDF document in the background."""
    from pypdf import PdfReader
    import io
    
    try:
        # Read PDF content
        pdf_bytes = await file.read()
        pdf_reader = PdfReader(io.BytesIO(pdf_bytes))
        
        full_text_list = []
        for i, page_obj in enumerate(pdf_reader.pages):
            text = page_obj.extract_text()
            if text:
                full_text_list.append(text)
                
        full_text = "\n".join(full_text_list)
        
        job_id = f"job_{uuid.uuid4().hex[:12]}"
        doc_id = f"doc_{uuid.uuid4().hex[:8]}"
        
        # Parse category mappings
        categories = ["Life & Rules"]
        if category_mapping:
            categories = [c.strip() for c in category_mapping.split(",") if c.strip()]
            
        metadata_base = {
            "doc_id": doc_id,
            "source_type": "PDF",
            "doc_url": source_url or "",
            "jilid": jilid or "",
            "page": page or 1
        }
        metadata_base.update(map_categories_to_meta(categories))
        
        background_tasks.add_task(
            process_and_index_document_bg,
            job_id,
            full_text,
            collection,
            title,
            metadata_base,
            chunk_size,
            overlap
        )
        
        return {
            "status": "processing",
            "job_id": job_id,
            "doc_id": doc_id,
            "filename": file.filename,
            "message": "Dokumen diterima. Proses indexing dimulai..."
        }
        
    except Exception as e:
        logger.error(f"Failed to initiate PDF indexing: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/index/upload-text")
async def upload_text(
    background_tasks: BackgroundTasks,
    payload: ManualTextUpload,
    current_user: User = Depends(get_current_admin)
):
    """Index manual copy-paste text content."""
    try:
        job_id = f"job_{uuid.uuid4().hex[:12]}"
        doc_id = f"doc_{uuid.uuid4().hex[:8]}"
        
        metadata_base = {
            "doc_id": doc_id,
            "source_type": "Manual",
            "doc_url": payload.source_url or "",
            "jilid": payload.jilid or "",
            "page": payload.page or 1
        }
        metadata_base.update(map_categories_to_meta(payload.category_mapping))
        
        background_tasks.add_task(
            process_and_index_document_bg,
            job_id,
            payload.content,
            payload.collection,
            payload.title,
            metadata_base,
            payload.chunk_size,
            payload.overlap
        )
        
        return {
            "status": "processing",
            "job_id": job_id,
            "doc_id": doc_id,
            "message": "Konten teks manual diterima. Proses indexing dimulai..."
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/index/status/{job_id}")
async def get_job_status(
    job_id: str,
    current_user: User = Depends(get_current_admin)
):
    """Check the processing status of background indexing job."""
    if job_id not in indexing_jobs:
        raise HTTPException(status_code=404, detail="Job indexing tidak ditemukan.")
    return indexing_jobs[job_id]

@router.get("/collections")
async def list_collections(
    current_user: User = Depends(get_current_admin)
):
    """List all collection metadata details from ChromaDB."""
    try:
        collections = chroma_config.list_collections()
        output = []
        for col in collections:
            # Count elements
            count = col.count()
            output.append({
                "name": col.name,
                "metadata": col.metadata or {},
                "count": count,
                "size_mb": round((count * 1500) / 1024 / 1024, 2)  # rough byte estimate
            })
        return {
            "status": "success",
            "collections": output
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/collections")
async def create_collection(
    payload: CollectionCreateRequest,
    current_user: User = Depends(get_current_admin)
):
    """Create a new collection schema inside ChromaDB."""
    try:
        metadata = {
            "description": payload.description or "",
            "source": payload.source or "",
            "category_mapping": ",".join(payload.category_mapping)
        }
        chroma_config.get_or_create_collection(
            name=payload.name,
            metadata=metadata
        )
        return {"status": "success", "message": f"Collection '{payload.name}' created."}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/collections/{name}")
async def delete_collection(
    name: str,
    current_user: User = Depends(get_current_admin)
):
    """Delete specified collection schema inside ChromaDB."""
    success = chroma_config.delete_collection(name)
    if not success:
        raise HTTPException(status_code=400, detail=f"Failed to delete collection: {name}")
    return {"status": "success", "message": f"Collection '{name}' deleted."}

@router.post("/debug/retrieve")
async def debug_retrieve(
    payload: DebugQueryRequest,
    current_user: User = Depends(get_current_admin)
):
    """Retrieve raw vector match results with scores."""
    retriever = ChromaDBRetriever()
    try:
        results = await retriever.retrieve_debug(
            query=payload.query,
            collection_name=payload.collection,
            top_k=payload.top_k
        )
        return results
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
