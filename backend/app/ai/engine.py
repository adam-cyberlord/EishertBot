"""
EISHERT BOT — Central AI Intelligence Engine
Wraps the OpenAI client. All AI reasoning goes through this module.
Model names are never hardcoded — always read from config.
"""
from __future__ import annotations

import json
import re
from typing import Any, Optional

import tiktoken
from openai import AsyncOpenAI
from tenacity import (
    retry,
    retry_if_exception_type,
    stop_after_attempt,
    wait_exponential,
)

from app.core.config import settings
from app.core.logging import get_logger

log = get_logger("ai_engine")

# Single shared async client — initialised lazily on first use
_client: Optional[AsyncOpenAI] = None


def get_client() -> AsyncOpenAI:
    global _client
    if _client is None:
        if not settings.OPENAI_API_KEY:
            raise RuntimeError(
                "OPENAI_API_KEY is not configured. Set it in your .env file."
            )
        _client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
    return _client


def count_tokens(text: str, model: str | None = None) -> int:
    """Estimate token count without calling the API."""
    model = model or settings.OPENAI_CHAT_MODEL
    try:
        enc = tiktoken.encoding_for_model(model)
    except KeyError:
        enc = tiktoken.get_encoding("cl100k_base")
    return len(enc.encode(text))


def _extract_json(text: str) -> Any:
    """Extract the first JSON object or array from a string."""
    # Try direct parse first
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    # Try extracting from markdown code block
    match = re.search(r"```(?:json)?\s*([\s\S]+?)```", text, re.IGNORECASE)
    if match:
        try:
            return json.loads(match.group(1).strip())
        except json.JSONDecodeError:
            pass
    # Try extracting first {...} or [...]
    for pattern in (r"\{[\s\S]*\}", r"\[[\s\S]*\]"):
        match = re.search(pattern, text)
        if match:
            try:
                return json.loads(match.group(0))
            except json.JSONDecodeError:
                continue
    raise ValueError(f"No valid JSON found in AI response: {text[:200]}")


@retry(
    retry=retry_if_exception_type(Exception),
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=2, max=20),
    reraise=True,
)
async def chat_completion(
    system_prompt: str,
    user_prompt: str,
    model: str | None = None,
    temperature: float | None = None,
    max_tokens: int | None = None,
    response_format: str = "text",   # "text" | "json"
) -> str:
    """
    Call the OpenAI chat completion API.
    Returns raw text. The caller is responsible for JSON parsing if needed.
    """
    model = model or settings.OPENAI_CHAT_MODEL
    temperature = temperature if temperature is not None else settings.OPENAI_TEMPERATURE
    max_tokens = max_tokens or settings.OPENAI_MAX_TOKENS

    client = get_client()

    kwargs: dict[str, Any] = {
        "model": model,
        "temperature": temperature,
        "max_tokens": max_tokens,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user",   "content": user_prompt},
        ],
    }

    # Request JSON mode where supported
    if response_format == "json":
        kwargs["response_format"] = {"type": "json_object"}

    log.info("ai_request", model=model, prompt_tokens=count_tokens(user_prompt))
    response = await client.chat.completions.create(**kwargs)
    content = response.choices[0].message.content or ""
    usage = response.usage
    log.info(
        "ai_response",
        model=model,
        prompt_tokens=usage.prompt_tokens if usage else 0,
        completion_tokens=usage.completion_tokens if usage else 0,
    )
    return content


async def structured_chat(
    system_prompt: str,
    user_prompt: str,
    model: str | None = None,
    temperature: float | None = None,
    max_tokens: int | None = None,
) -> Any:
    """Call the AI and parse the response as JSON. Raises ValueError on parse failure."""
    text = await chat_completion(
        system_prompt=system_prompt,
        user_prompt=user_prompt,
        model=model,
        temperature=temperature,
        max_tokens=max_tokens,
        response_format="json",
    )
    return _extract_json(text)


@retry(
    retry=retry_if_exception_type(Exception),
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=2, max=20),
    reraise=True,
)
async def create_embedding(text: str) -> list[float]:
    """Create a vector embedding for a text string."""
    if not text or not text.strip():
        raise ValueError("Cannot embed empty text")

    # Truncate if too long (8191 token limit for text-embedding-3-small)
    tokens = count_tokens(text, model=settings.OPENAI_EMBEDDING_MODEL)
    if tokens > 8000:
        # Rough char truncation — tiktoken truncation is expensive at scale
        text = text[: int(len(text) * 8000 / tokens)]

    client = get_client()
    response = await client.embeddings.create(
        model=settings.OPENAI_EMBEDDING_MODEL,
        input=text,
        dimensions=settings.OPENAI_EMBEDDING_DIMENSIONS,
    )
    return response.data[0].embedding


async def get_ai_status() -> dict:
    """Return basic status info about the AI engine configuration."""
    return {
        "chat_model": settings.OPENAI_CHAT_MODEL,
        "embedding_model": settings.OPENAI_EMBEDDING_MODEL,
        "api_key_configured": bool(settings.OPENAI_API_KEY),
        "max_tokens": settings.OPENAI_MAX_TOKENS,
        "temperature": settings.OPENAI_TEMPERATURE,
    }
