"""LLM client abstraction supporting Gemini API, OpenAI-compatible API, and deterministic Demo mode."""

from __future__ import annotations

from typing import Optional

from app.config import settings


class LLMClient:
    """Provides optional LLM enhancement on top of grounded specialist outputs without ever fabricating facts."""

    @property
    def mode(self) -> str:
        return settings.resolved_ai_mode

    async def enhance_explanation(
        self,
        system_prompt: str,
        user_prompt: str,
        fallback_text: str,
    ) -> tuple[str, str]:
        """Returns (response_text, provider_used). Falls back deterministically if no key or call fails."""
        mode = self.mode
        if mode == "demo":
            return fallback_text, "demo"

        if mode == "gemini" and settings.gemini_api_key:
            try:
                from google import genai  # type: ignore

                client = genai.Client(api_key=settings.gemini_api_key)
                response = client.models.generate_content(
                    model=settings.gemini_model,
                    contents=f"{system_prompt}\n\n{user_prompt}",
                )
                text = (response.text or "").strip()
                if text:
                    return text, "gemini"
            except Exception:
                return fallback_text, "demo-fallback"

        if mode == "openai" and settings.openai_api_key:
            try:
                from openai import AsyncOpenAI  # type: ignore

                client = AsyncOpenAI(
                    api_key=settings.openai_api_key,
                    base_url=settings.openai_base_url,
                )
                completion = await client.chat.completions.create(
                    model=settings.openai_model,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt},
                    ],
                    temperature=0.2,
                )
                text = (completion.choices[0].message.content or "").strip()
                if text:
                    return text, "openai"
            except Exception:
                return fallback_text, "demo-fallback"

        return fallback_text, "demo"


llm_client = LLMClient()
