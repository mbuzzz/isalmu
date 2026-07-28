import json
import logging
import asyncio
import time
from typing import AsyncGenerator, Dict, Any, List
from fastapi import APIRouter, Request, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from services.query_processor import QueryProcessor
from services.chromadb_service import ChromaDBRetriever
from services.context_builder import ContextBuilder
from services.prompt_service import PromptService
from services.llm_service import LLMService

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/v1", tags=["openai_compat"])

# ── OpenAI Compatibility Schemas ──────────────────────────────
class Message(BaseModel):
    role: str
    content: str

class ChatCompletionRequest(BaseModel):
    model: str
    messages: List[Message]
    stream: bool = False
    temperature: float = 0.3
    max_tokens: int = 2000

# ── Endpoints ────────────────────────────────────────────────
@router.get("/models")
async def list_models():
    """Mock OpenAI models endpoint so Open WebUI can discover our RAG model."""
    return {
        "object": "list",
        "data": [
            {
                "id": "isalmu-rag",
                "object": "model",
                "created": int(time.time()),
                "owned_by": "isalmu",
                "permission": [],
                "root": "isalmu-rag",
                "parent": None,
            }
        ]
    }

@router.post("/chat/completions")
async def chat_completions(request: ChatCompletionRequest):
    """
    OpenAI-compatible chat completions endpoint.
    This acts as a bridge between Open WebUI and our RAG pipeline.
    """
    retriever = ChromaDBRetriever()
    context_builder = ContextBuilder()
    prompt_service = PromptService()
    llm_service = LLMService()
    
    # Extract the last user message
    user_message = ""
    for msg in reversed(request.messages):
        if msg.role == "user":
            user_message = msg.content
            break
            
    if not user_message:
        raise HTTPException(status_code=400, detail="No user message found")

    # RAG Pipeline execution
    try:
        normalized_query = QueryProcessor.normalize_query(user_message)
        intent = QueryProcessor.detect_intent(user_message)
        
        # Default persona for Open WebUI integration
        persona = "Life & Rules"
        
        # Retrieve context
        chunks, avg_similarity = await retriever.retrieve(
            query=normalized_query,
            persona=persona,
            collection_name="tarjih_hpt_v1",
            top_k=5,
            similarity_threshold=0.25
        )
        
        # Build context
        context = context_builder.build_context(chunks, max_context_tokens=3000)
        system_prompt = prompt_service.get_system_prompt(persona, intent)
        
        # Build prompt
        full_prompt = f"{system_prompt}\n\n{context}\n\nPertanyaan user:\n{user_message}\n\nJawaban:"
        
        # Extract citations to append at the end
        citations = context_builder.get_citations_from_chunks(chunks)
        citation_text = ""
        if citations:
            citation_text = "\n\n---\n**📚 Referensi & Sumber:**\n"
            for idx, cit in enumerate(citations, 1):
                citation_text += f"{idx}. **{cit['source_name']}**"
                if cit.get('jilid'): citation_text += f" Jilid {cit['jilid']}"
                if cit.get('page'): citation_text += f" Hal. {cit['page']}"
                citation_text += f"\n"

    except Exception as e:
        logger.error(f"Error in RAG retrieval: {e}")
        full_prompt = user_message  # Fallback
        citation_text = ""

    # Streaming Response
    if request.stream:
        async def generate_stream() -> AsyncGenerator[str, None]:
            chat_id = f"chatcmpl-{int(time.time())}"
            
            # Initial chunk
            yield f"data: {json.dumps({'id': chat_id, 'object': 'chat.completion.chunk', 'created': int(time.time()), 'model': request.model, 'choices': [{'index': 0, 'delta': {'role': 'assistant'}, 'finish_reason': None}]})}\n\n"
            
            # Stream tokens
            async for token in llm_service.stream_generate(full_prompt, temperature=request.temperature, max_output_tokens=request.max_tokens):
                chunk_data = {
                    "id": chat_id,
                    "object": "chat.completion.chunk",
                    "created": int(time.time()),
                    "model": request.model,
                    "choices": [{"index": 0, "delta": {"content": token}, "finish_reason": None}]
                }
                yield f"data: {json.dumps(chunk_data)}\n\n"
                
            # Stream citations at the end
            if citation_text:
                # Send citation in small chunks to simulate typing
                cit_chunk = {
                    "id": chat_id,
                    "object": "chat.completion.chunk",
                    "created": int(time.time()),
                    "model": request.model,
                    "choices": [{"index": 0, "delta": {"content": citation_text}, "finish_reason": None}]
                }
                yield f"data: {json.dumps(cit_chunk)}\n\n"
                
            # Finish chunk
            final_chunk = {
                "id": chat_id,
                "object": "chat.completion.chunk",
                "created": int(time.time()),
                "model": request.model,
                "choices": [{"index": 0, "delta": {}, "finish_reason": "stop"}]
            }
            yield f"data: {json.dumps(final_chunk)}\n\n"
            yield "data: [DONE]\n\n"

        return StreamingResponse(generate_stream(), media_type="text/event-stream")
    
    # Non-streaming Response
    else:
        accumulated_tokens = []
        async for token in llm_service.stream_generate(full_prompt, temperature=request.temperature, max_output_tokens=request.max_tokens):
            accumulated_tokens.append(token)
            
        final_response = "".join(accumulated_tokens) + citation_text
        
        return {
            "id": f"chatcmpl-{int(time.time())}",
            "object": "chat.completion",
            "created": int(time.time()),
            "model": request.model,
            "choices": [
                {
                    "index": 0,
                    "message": {
                        "role": "assistant",
                        "content": final_response
                    },
                    "finish_reason": "stop"
                }
            ],
            "usage": {
                "prompt_tokens": len(full_prompt.split()),
                "completion_tokens": len(final_response.split()),
                "total_tokens": len(full_prompt.split()) + len(final_response.split())
            }
        }
