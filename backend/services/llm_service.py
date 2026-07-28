import os
import logging
import asyncio
from typing import AsyncGenerator, List, Dict, Any
import openai

logger = logging.getLogger(__name__)


class LLMService:
    def __init__(self):
        self.sumopod_key = os.getenv("SUMOPOD_API_KEY", "sk-TmOImxEYGencx4thRBl15Q")
        self.sumopod_base = os.getenv("SUMOPOD_API_BASE", "https://ai.sumopod.com/v1")
        self.sumopod_model = os.getenv("SUMOPOD_MODEL", "deepseek-v4-pro")

        self.ninerouter_key = os.getenv("OPENAI_API_KEY", "")
        self.ninerouter_base = os.getenv("OPENAI_API_BASE", "http://localhost:20128/v1")
        self.ninerouter_model = os.getenv("LLM_MODEL", "ag/gemini-3-flash")

        if self.sumopod_key:
            self.sumopod_client = openai.AsyncOpenAI(
                api_key=self.sumopod_key,
                base_url=self.sumopod_base,
                timeout=120.0
            )
            logger.info(f"Sumopod LLM primary provider ready: {self.sumopod_model}")
        else:
            self.sumopod_client = None
            logger.warning("SUMOPOD_API_KEY not set, Sumopod unavailable.")

        if self.ninerouter_key:
            self.ninerouter_client = openai.AsyncOpenAI(
                api_key=self.ninerouter_key,
                base_url=self.ninerouter_base,
                timeout=120.0
            )
            logger.info(f"9router LLM fallback ready: {self.ninerouter_model}")
        else:
            self.ninerouter_client = None
            logger.warning("OPENAI_API_KEY (9router) not set, fallback unavailable.")

    async def _stream_from_client(
        self,
        client,
        model: str,
        messages: List[Dict[str, Any]],
        temperature: float,
        max_output_tokens: int
    ) -> AsyncGenerator[str, None]:
        response = await client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_output_tokens,
            stream=True
        )
        async for chunk in response:
            if chunk.choices and len(chunk.choices) > 0:
                token = chunk.choices[0].delta.content
                if token:
                    yield token

    async def stream_generate(
        self,
        messages: List[Dict[str, Any]],
        temperature: float = 0.3,
        max_output_tokens: int = 100000
    ) -> AsyncGenerator[str, None]:
        providers = []
        if self.ninerouter_client:
            providers.append((self.ninerouter_client, self.ninerouter_model, "9router"))
        if self.sumopod_client:
            providers.append((self.sumopod_client, self.sumopod_model, "Sumopod"))

        if not providers:
            mock = (
                "Ini adalah simulasi jawaban isalmu AI (belum terhubung ke provider).\n\n"
                "Menurut pandangan Muhammadiyah, segala permasalahan hukum harus dikembalikan kepada Al-Quran dan As-Sunnah "
                "dengan menggunakan manhaj ijtihad yang benar dan bertanggung jawab."
            )
            for word in mock.split(" "):
                yield word + " "
                await asyncio.sleep(0.05)
            return

        last_error = None
        for client, model, name in providers:
            try:
                logger.info(f"Generating with {name} ({model})...")
                token_count = 0
                async for token in self._stream_from_client(client, model, messages, temperature, max_output_tokens):
                    yield token
                    token_count += 1
                logger.info(f"{name} returned {token_count} tokens.")
                return
            except Exception as e:
                last_error = e
                logger.warning(f"{name} failed: {e}. Trying next provider...")
                continue

        logger.error(f"All providers failed. Last error: {last_error}")
        yield f"\nMaaf, semua provider AI sedang tidak tersedia. Silakan coba lagi sebentar.\n"
