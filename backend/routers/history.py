import json
import logging
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from core.database import get_db
from models.user import User, Chat, Message
from models.schemas import ChatHistoryResponse, ChatDetailResponse, MessageResponse, ChatShareRequest, ChatShareResponse
from routers.auth import get_current_user

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1/history", tags=["history"])

@router.get("/chats", response_model=List[ChatHistoryResponse])
async def get_user_chats(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Ambil daftar riwayat chat user (tanpa isi pesan, hanya meta/judul)."""
    chats = db.query(Chat).filter(Chat.user_id == current_user.id).order_by(Chat.updated_at.desc()).all()
    return chats

@router.get("/chats/{chat_id}", response_model=ChatDetailResponse)
async def get_chat_detail(
    chat_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Ambil isi lengkap suatu chat (termasuk semua messages)."""
    chat = db.query(Chat).filter(Chat.id == chat_id, Chat.user_id == current_user.id).first()
    if not chat:
        raise HTTPException(status_code=404, detail="Chat tidak ditemukan")
        
    messages_res = []
    for m in chat.messages:
        citations = []
        if m.citations:
            try:
                citations = json.loads(m.citations)
            except:
                pass
        messages_res.append(MessageResponse(
            id=m.id,
            role=m.role,
            content=m.content,
            citations=citations,
            created_at=m.created_at
        ))
        
    return ChatDetailResponse(
        id=chat.id,
        title=chat.title,
        persona=chat.persona,
        share_id=chat.share_id,
        created_at=chat.created_at,
        updated_at=chat.updated_at,
        messages=messages_res
    )

@router.post("/share", response_model=ChatShareResponse)
async def share_chat(
    payload: ChatShareRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Buat link sharing public untuk suatu percakapan."""
    import uuid
    chat = db.query(Chat).filter(Chat.id == payload.chat_id, Chat.user_id == current_user.id).first()
    if not chat:
        raise HTTPException(status_code=404, detail="Chat tidak ditemukan")
        
    if not chat.share_id:
        chat.share_id = str(uuid.uuid4())[:12]
        db.commit()
        
    return ChatShareResponse(
        share_id=chat.share_id,
        url=f"/share/{chat.share_id}"
    )

@router.get("/shared/{share_id}", response_model=ChatDetailResponse)
async def get_shared_chat(
    share_id: str,
    db: Session = Depends(get_db)
):
    """Ambil isi chat yang di-share tanpa perlu login."""
    chat = db.query(Chat).filter(Chat.share_id == share_id).first()
    if not chat:
        raise HTTPException(status_code=404, detail="Shared chat tidak ditemukan")
        
    messages_res = []
    for m in chat.messages:
        citations = []
        if m.citations:
            try:
                citations = json.loads(m.citations)
            except:
                pass
        messages_res.append(MessageResponse(
            id=m.id,
            role=m.role,
            content=m.content,
            citations=citations,
            created_at=m.created_at
        ))
        
    return ChatDetailResponse(
        id=chat.id,
        title=chat.title,
        persona=chat.persona,
        share_id=chat.share_id,
        created_at=chat.created_at,
        updated_at=chat.updated_at,
        messages=messages_res
    )

@router.delete("/chats/{chat_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_chat(
    chat_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Hapus sebuah riwayat percakapan."""
    chat = db.query(Chat).filter(Chat.id == chat_id, Chat.user_id == current_user.id).first()
    if not chat:
        raise HTTPException(status_code=404, detail="Chat tidak ditemukan")
        
    db.delete(chat)
    db.commit()
    return None
