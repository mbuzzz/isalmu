from pydantic import BaseModel, Field, EmailStr
from typing import Optional, List, Dict, Any

# ── Auth Schemas ──────────────────────────────────────────────
class UserRegisterRequest(BaseModel):
    email: EmailStr
    username: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=6)

class UserLoginRequest(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    id: int
    email: str
    username: str
    role: str
    is_active: bool
    avatar_url: Optional[str] = None

    class Config:
        from_attributes = True

class UserUpdateRequest(BaseModel):
    username: Optional[str] = None
    email: Optional[EmailStr] = None
    password: Optional[str] = Field(None, min_length=6)
    avatar_url: Optional[str] = None

class AdminUserCreateRequest(BaseModel):
    username: str
    email: EmailStr
    password: str
    role: str = "user"
    is_active: bool = True

class AdminUserUpdateRequest(BaseModel):
    username: Optional[str] = None
    email: Optional[EmailStr] = None
    password: Optional[str] = None
    role: Optional[str] = None
    is_active: Optional[bool] = None

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse

class TokenRefreshRequest(BaseModel):
    access_token: str

# ── Chat Schemas ──────────────────────────────────────────────
class ChatOptions(BaseModel):
    top_k: int = Field(default=6, ge=1, le=20)
    similarity_threshold: float = Field(default=0.5, ge=0.0, le=1.0)
    max_context_tokens: int = Field(default=3500, ge=500, le=8000)
    temperature: float = Field(default=0.3, ge=0.0, le=2.0)
    max_output_tokens: int = Field(default=100000, ge=100, le=500000)
    collection: str = Field(default="tarjih_hpt_v1")

class ChatStreamRequest(BaseModel):
    message: str = Field(..., min_length=1)
    persona: str = Field(default="Life & Rules")
    chat_id: Optional[str] = None
    options: ChatOptions = Field(default_factory=ChatOptions)

# ── History Schemas ───────────────────────────────────────────
class MessageResponse(BaseModel):
    id: int
    role: str
    content: str
    citations: Optional[List[Dict[str, Any]]] = None
    created_at: Any

    class Config:
        from_attributes = True

class ChatHistoryResponse(BaseModel):
    id: str
    title: str
    persona: str
    share_id: Optional[str] = None
    created_at: Any
    updated_at: Any

    class Config:
        from_attributes = True

class ChatDetailResponse(ChatHistoryResponse):
    messages: List[MessageResponse]

class ChatShareRequest(BaseModel):
    chat_id: str

class ChatShareResponse(BaseModel):
    share_id: str
    url: str

class AnalyticsResponse(BaseModel):
    total_users: int
    active_users: int
    total_chats: int
    total_messages: int
    chats_by_persona: Dict[str, int]
    recent_users: List[UserResponse]

class DebugQueryRequest(BaseModel):
    query: str
    persona: str = "Life & Rules"
    collection: str = "tarjih_hpt_v1"
    top_k: int = 10

class ManualTextUpload(BaseModel):
    title: str = Field(..., min_length=1)
    content: str = Field(..., min_length=1)
    collection: str = Field(default="tarjih_hpt_v1")
    source_url: Optional[str] = None
    jilid: Optional[str] = None
    page: Optional[int] = None
    section: Optional[str] = None
    chunk_size: int = Field(default=600, ge=100)
    overlap: int = Field(default=100, ge=0)
    category_mapping: List[str] = Field(default_factory=lambda: ["Life & Rules"])

class CollectionCreateRequest(BaseModel):
    name: str = Field(..., min_length=3, max_length=63)
    description: Optional[str] = None
    source: Optional[str] = None
    category_mapping: List[str] = Field(default_factory=lambda: ["Life & Rules"])
