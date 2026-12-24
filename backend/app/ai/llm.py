"""
Unified LLM client abstraction.
Supports Gemini, OpenAI, and Anthropic with graceful configuration detection.
"""

from __future__ import annotations
from app.core.config import settings


class LLMClient:
    """Thin wrapper around provider SDKs with streaming support."""

    def __init__(self):
        self.provider = settings.LLM_PROVIDER
        self._client = None

    def is_configured(self) -> bool:
        return settings.has_llm_key

    def _get_client(self):
        if self._client:
            return self._client

        if not self.is_configured():
            raise RuntimeError(
                f"LLM provider '{self.provider}' is not configured. "
                "Set a valid API key in backend/.env."
            )

        if self.provider == "gemini":
            import google.generativeai as genai
            genai.configure(api_key=settings.GEMINI_API_KEY)
            self._client = genai.GenerativeModel(settings.GEMINI_MODEL)
        elif self.provider == "openai":
            from openai import AsyncOpenAI
            self._client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        elif self.provider == "anthropic":
            import anthropic
            self._client = anthropic.AsyncAnthropic(api_key=settings.ANTHROPIC_API_KEY)
        else:
            raise ValueError(f"Unknown LLM provider: {self.provider}")
        return self._client

    async def generate(self, prompt: str, system: str | None = None, temperature: float = 0.7) -> str:
        """Generate a complete response (non-streaming)."""
        client = self._get_client()

        if self.provider == "gemini":
            full_prompt = f"{system}\n\n{prompt}" if system else prompt
            response = await client.generate_content_async(full_prompt)
            return response.text

        elif self.provider == "openai":
            messages = []
            if system:
                messages.append({"role": "system", "content": system})
            messages.append({"role": "user", "content": prompt})
            response = await client.chat.completions.create(
                model=settings.OPENAI_MODEL,
                messages=messages,
                temperature=temperature,
            )
            return response.choices[0].message.content or ""

        elif self.provider == "anthropic":
            response = await client.messages.create(
                model=settings.ANTHROPIC_MODEL,
                max_tokens=4096,
                system=system or "",
                messages=[{"role": "user", "content": prompt}],
            )
            return response.content[0].text

        raise ValueError(f"Unknown LLM provider: {self.provider}")

    async def stream(self, prompt: str, system: str | None = None):
        """Yield text chunks as they are generated."""
        client = self._get_client()

        if self.provider == "gemini":
            full_prompt = f"{system}\n\n{prompt}" if system else prompt
            response = await client.generate_content_async(full_prompt, stream=True)
            async for chunk in response:
                if getattr(chunk, "text", None):
                    yield chunk.text

        elif self.provider == "openai":
            messages = []
            if system:
                messages.append({"role": "system", "content": system})
            messages.append({"role": "user", "content": prompt})
            stream = await client.chat.completions.create(
                model=settings.OPENAI_MODEL,
                messages=messages,
                stream=True,
            )
            async for chunk in stream:
                delta = chunk.choices[0].delta.content
                if delta:
                    yield delta

        elif self.provider == "anthropic":
            async with client.messages.stream(
                model=settings.ANTHROPIC_MODEL,
                max_tokens=4096,
                system=system or "",
                messages=[{"role": "user", "content": prompt}],
            ) as stream:
                async for text in stream.text_stream:
                    yield text


_llm_client: LLMClient | None = None


def get_llm_client() -> LLMClient:
    global _llm_client
    if _llm_client is None:
        _llm_client = LLMClient()
    return _llm_client
