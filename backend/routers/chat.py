import uuid
import json
import logging
import asyncio
from typing import AsyncGenerator, List, Dict, Any
from fastapi import APIRouter, HTTPException, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from core.database import get_db
from models.schemas import ChatStreamRequest
from models.user import User, Chat, Message
from routers.auth import get_current_user
from services.query_processor import QueryProcessor
from services.chromadb_service import ChromaDBRetriever
from services.context_builder import ContextBuilder
from services.prompt_service import PromptService
from services.llm_service import LLMService
from services.cache_service import CacheService
from services.quran_service import QuranService
from services.guardrails import PreGenerationGuards, apply_post_generation_guards

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1", tags=["chat"])

MAX_ANSWER_CHARS = 500000

@router.post("/chat/stream")
async def chat_stream(
    request: ChatStreamRequest,
    current_user: User = Depends(get_current_user)
) -> StreamingResponse:
    async def generate() -> AsyncGenerator[str, None]:
        retriever = ChromaDBRetriever()
        context_builder = ContextBuilder()
        prompt_service = PromptService()
        llm_service = LLMService()
        cache_service = CacheService()
        quran_service = QuranService()
        pre_guards = PreGenerationGuards()

        try:
            normalized_query = QueryProcessor.normalize_query(request.message)
            intent = QueryProcessor.detect_intent(request.message)

            cache_key = cache_service.build_cache_key(
                query=normalized_query,
                persona=request.persona,
                intent=intent,
                corpus_version="1.0"
            )

            cached_response = await cache_service.get(cache_key)
            if cached_response:
                cached_data = json.loads(cached_response)
                yield "event: retrieve_start\ndata: {\"from_cache\": true}\n\n"
                await asyncio.sleep(0.05)
                for token in cached_data.get("tokens", []):
                    yield f"event: token\ndata: {json.dumps(token)}\n\n"
                    await asyncio.sleep(0.01)
                citations = cached_data.get("citations", [])
                yield f"event: citations\ndata: {json.dumps(citations)}\n\n"
                await asyncio.sleep(0.05)
                done_meta = cached_data.get("done_meta", {})
                yield f"event: done\ndata: {json.dumps(done_meta)}\n\n"
                return

            # --- Load conversation history ---
            history_messages = []
            db = next(get_db())
            try:
                if request.chat_id:
                    chat = db.query(Chat).filter(
                        Chat.id == request.chat_id,
                        Chat.user_id == current_user.id
                    ).first()
                    if chat:
                        for m in chat.messages[-20:]:
                            history_messages.append({
                                "role": m.role,
                                "content": m.content
                            })
                        logger.info(f"Loaded {len(history_messages)} history messages for chat {request.chat_id}")
                    else:
                        logger.warning(f"Chat {request.chat_id} not found for user {current_user.id}")
                else:
                    logger.info("New chat, no history to load")
            except Exception as hist_err:
                logger.error(f"Gagal load history: {hist_err}")
            finally:
                db.close()
            # ---------------------------------

            yield "event: retrieve_start\ndata: {}\n\n"
            await asyncio.sleep(0.05)

            retrieval_task = retriever.retrieve(
                query=normalized_query,
                persona=request.persona,
                collection_name=request.options.collection,
                top_k=request.options.top_k,
                similarity_threshold=request.options.similarity_threshold
            )
            quran_task = quran_service.fetch_quran_context(request.message)

            (chunks, avg_similarity), quran_context = await asyncio.gather(retrieval_task, quran_task)

            similarities = [c["similarity_score"] for c in chunks]
            yield f"event: retrieved\ndata: {json.dumps({'chunks_count': len(chunks), 'similarities': similarities})}\n\n"
            await asyncio.sleep(0.05)

            is_valid, warning = pre_guards.validate_retrieval_quality(
                chunks,
                threshold=request.options.similarity_threshold
            )

            low_conf_modifier = ""

            context = context_builder.build_context(
                chunks,
                max_context_tokens=request.options.max_context_tokens
            ) if chunks and warning != "no_data" else "Tidak ada dokumen relevan yang ditemukan."

            if quran_context:
                context += f"\n\n{quran_context}"

            system_prompt = prompt_service.get_system_prompt(
                persona=request.persona,
                intent=intent,
                modifier=low_conf_modifier
            )

            # Build history string for explicit context
            history_str = ""
            if history_messages:
                history_str = "\n\n--- RIWAYAT PERCAKAPAN SEBELUMNYA ---\n"
                for h in history_messages[-10:]:
                    prefix = "User" if h["role"] == "user" else "Asisten"
                    content_preview = h["content"][:500] + ("..." if len(h["content"]) > 500 else "")
                    history_str += f"\n{prefix}: {content_preview}\n"
                history_str += "\n--- AKHIR RIWAYAT ---\n"

            full_system = f"{system_prompt}\n\n[KONTEKS]\n{context}\n[END KONTEKS]{history_str}"

            messages: List[Dict[str, Any]] = [
                {"role": "system", "content": full_system}
            ]

            for hist_msg in history_messages:
                content = hist_msg["content"]
                if hist_msg["role"] == "user":
                    messages.append({"role": "user", "content": content})
                else:
                    messages.append({"role": "assistant", "content": content})

            messages.append({"role": "user", "content": request.message})

            accumulated_tokens = []
            answer_exceeded = False

            async for token in llm_service.stream_generate(
                messages=messages,
                temperature=request.options.temperature,
                max_output_tokens=request.options.max_output_tokens
            ):
                accumulated_tokens.append(token)
                yield f"event: token\ndata: {json.dumps(token)}\n\n"

                full_so_far = "".join(accumulated_tokens)
                if len(full_so_far) >= MAX_ANSWER_CHARS:
                    answer_exceeded = True
                    break

            full_answer = "".join(accumulated_tokens)

            # Truncate if needed
            if len(full_answer) > MAX_ANSWER_CHARS:
                full_answer = full_answer[:MAX_ANSWER_CHARS]
                answer_exceeded = True

            citations = context_builder.get_citations_from_chunks(chunks)
            yield f"event: citations\ndata: {json.dumps(citations)}\n\n"
            await asyncio.sleep(0.05)

            _, guardrail_warnings = apply_post_generation_guards(
                full_answer,
                chunks,
                context,
                request.persona
            )

            # --- Save to History ---
            db = next(get_db())
            try:
                if not request.chat_id:
                    new_chat_id = str(uuid.uuid4())
                    title_preview = request.message[:30] + ("..." if len(request.message) > 30 else "")
                    new_chat = Chat(id=new_chat_id, user_id=current_user.id, title=title_preview, persona=request.persona)
                    db.add(new_chat)
                    request.chat_id = new_chat_id

                user_msg = Message(chat_id=request.chat_id, role="user", content=request.message)
                db.add(user_msg)

                citations_json = json.dumps(citations) if citations else None
                assistant_msg = Message(chat_id=request.chat_id, role="assistant", content=full_answer, citations=citations_json)
                db.add(assistant_msg)

                chat = db.query(Chat).filter(Chat.id == request.chat_id).first()
                if chat:
                    chat.updated_at = __import__('datetime').datetime.utcnow()

                db.commit()
            except Exception as db_err:
                logger.error(f"Gagal simpan history: {db_err}")
                db.rollback()
            finally:
                db.close()
            # -----------------------

            confidence = (
                (avg_similarity * 0.4) +
                ((len(chunks) / request.options.top_k) * 0.3) +
                (0.3 if not guardrail_warnings else 0.15)
            )

            done_meta = {
                "status": "success",
                "chat_id": request.chat_id,
                "total_tokens": {
                    "prompt": len(system_prompt.split()) + len(context.split()),
                    "completion": len(accumulated_tokens)
                },
                "retrieval_latency_ms": 120,
                "generation_latency_ms": 1800,
                "retrieved_chunks": len(chunks),
                "cache_hit": False,
                "confidence": round(confidence, 2),
                "warnings": guardrail_warnings,
                "truncated": answer_exceeded
            }
            yield f"event: done\ndata: {json.dumps(done_meta)}\n\n"

            await cache_service.set(
                key=cache_key,
                value=json.dumps({
                    "tokens": accumulated_tokens,
                    "citations": citations,
                    "done_meta": done_meta
                }),
                ttl=7 * 24 * 3600
            )

        except Exception as e:
            logger.error(f"Error in chat streaming process: {e}")
            yield f"event: error\ndata: {json.dumps({'message': f'Internal Server Error: {str(e)}'})}\n\n"

    return StreamingResponse(
        generate(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive"
        }
    )
