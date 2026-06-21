import hashlib
import json
from collections.abc import AsyncIterator
from typing import Protocol

import httpx

from app.core.config import settings


class AIProvider(Protocol):
    async def embed(self, text: str) -> list[float]:
        ...

    async def complete(self, *, prompt: str, stream: bool = False) -> str:
        ...

    async def stream_complete(self, *, prompt: str) -> AsyncIterator[str]:
        ...


def deterministic_embedding(text: str, dimensions: int = 1536) -> list[float]:
    vector = [0.0] * dimensions
    tokens = text.lower().split()
    for token in tokens or [text[:64]]:
        digest = hashlib.sha256(token.encode()).digest()
        index = int.from_bytes(digest[:4], "big") % dimensions
        vector[index] += 1.0
    norm = sum(value * value for value in vector) ** 0.5 or 1.0
    return [value / norm for value in vector]


class OpenAIProvider:
    async def embed(self, text: str) -> list[float]:
        if not settings.openai_api_key:
            return deterministic_embedding(text)
        async with httpx.AsyncClient(timeout=60) as client:
            response = await client.post(
                "https://api.openai.com/v1/embeddings",
                headers={"Authorization": f"Bearer {settings.openai_api_key}"},
                json={"model": settings.embedding_model, "input": text},
            )
            response.raise_for_status()
            return response.json()["data"][0]["embedding"]

    async def complete(self, *, prompt: str, stream: bool = False) -> str:
        if not settings.openai_api_key:
            return fallback_answer(prompt)
        async with httpx.AsyncClient(timeout=90) as client:
            response = await client.post(
                "https://api.openai.com/v1/chat/completions",
                headers={"Authorization": f"Bearer {settings.openai_api_key}"},
                json={
                    "model": settings.chat_model,
                    "messages": [{"role": "user", "content": prompt}],
                    "temperature": 0.2,
                    "stream": False,
                },
            )
            response.raise_for_status()
            return response.json()["choices"][0]["message"]["content"]

    async def stream_complete(self, *, prompt: str) -> AsyncIterator[str]:
        text = await self.complete(prompt=prompt)
        for word in text.split(" "):
            yield word + " "


class GeminiProvider:
    async def embed(self, text: str) -> list[float]:
        if not settings.gemini_api_key:
            return deterministic_embedding(text)
        async with httpx.AsyncClient(timeout=60) as client:
            response = await client.post(
                f"https://generativelanguage.googleapis.com/v1beta/models/text-embedding-004:embedContent?key={settings.gemini_api_key}",
                json={"content": {"parts": [{"text": text}]}},
            )
            response.raise_for_status()
            values = response.json()["embedding"]["values"]
            return pad_embedding(values)

    async def complete(self, *, prompt: str, stream: bool = False) -> str:
        if not settings.gemini_api_key:
            return fallback_answer(prompt)
        async with httpx.AsyncClient(timeout=90) as client:
            response = await client.post(
                f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={settings.gemini_api_key}",
                json={"contents": [{"parts": [{"text": prompt}]}]},
            )
            response.raise_for_status()
            parts = response.json()["candidates"][0]["content"]["parts"]
            return "\n".join(part.get("text", "") for part in parts)

    async def stream_complete(self, *, prompt: str) -> AsyncIterator[str]:
        text = await self.complete(prompt=prompt)
        for word in text.split(" "):
            yield word + " "


class OllamaProvider:
    async def embed(self, text: str) -> list[float]:
        async with httpx.AsyncClient(timeout=60) as client:
            try:
                response = await client.post(
                    f"{settings.ollama_base_url}/api/embeddings",
                    json={"model": settings.embedding_model, "prompt": text},
                )
                response.raise_for_status()
                return pad_embedding(response.json()["embedding"])
            except httpx.HTTPError:
                return deterministic_embedding(text)

    async def complete(self, *, prompt: str, stream: bool = False) -> str:
        async with httpx.AsyncClient(timeout=90) as client:
            try:
                response = await client.post(
                    f"{settings.ollama_base_url}/api/generate",
                    json={"model": settings.chat_model, "prompt": prompt, "stream": False},
                )
                response.raise_for_status()
                return response.json().get("response", "")
            except httpx.HTTPError:
                return fallback_answer(prompt)

    async def stream_complete(self, *, prompt: str) -> AsyncIterator[str]:
        async with httpx.AsyncClient(timeout=90) as client:
            try:
                async with client.stream(
                    "POST",
                    f"{settings.ollama_base_url}/api/generate",
                    json={"model": settings.chat_model, "prompt": prompt, "stream": True},
                ) as response:
                    response.raise_for_status()
                    async for line in response.aiter_lines():
                        if line:
                            yield json.loads(line).get("response", "")
                return
            except httpx.HTTPError:
                pass
        text = fallback_answer(prompt)
        for word in text.split(" "):
            yield word + " "


def pad_embedding(values: list[float], dimensions: int = 1536) -> list[float]:
    if len(values) == dimensions:
        return values
    if len(values) > dimensions:
        return values[:dimensions]
    return values + [0.0] * (dimensions - len(values))


def fallback_answer(prompt: str) -> str:
    return (
        "I found relevant KnowledgeForge context and generated a local fallback answer. "
        "Configure an OpenAI, Gemini, or Ollama provider for model-authored responses.\n\n"
        f"Question and context summary:\n{prompt[:1800]}"
    )


def get_ai_provider(name: str | None = None) -> AIProvider:
    provider = name or settings.default_ai_provider
    if provider == "gemini":
        return GeminiProvider()
    if provider == "ollama":
        return OllamaProvider()
    return OpenAIProvider()
