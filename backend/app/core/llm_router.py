import json
import httpx
from typing import Dict, Any, Optional, List
from app.core.config import get_settings
import logging

logger = logging.getLogger(__name__)
settings = get_settings()

class LLMClient:
    def __init__(self, provider: str):
        self.provider = provider.lower()
        self.config = self._get_config()

    def _get_config(self) -> Dict[str, str]:
        configs = {
            "claude": {
                "api_key": settings.ANTHROPIC_API_KEY,
                "base_url": settings.ANTHROPIC_BASE_URL,
                "model": settings.ANTHROPIC_MODEL,
                "headers": {"x-api-key": settings.ANTHROPIC_API_KEY, "anthropic-version": "2023-06-01"},
                "endpoint": "/v1/messages"
            },
            "gpt": {
                "api_key": settings.OPENAI_API_KEY,
                "base_url": settings.OPENAI_BASE_URL,
                "model": settings.OPENAI_MODEL,
                "headers": {"Authorization": f"Bearer {settings.OPENAI_API_KEY}"},
                "endpoint": "/v1/chat/completions"
            },
            "gemini": {
                "api_key": settings.GOOGLE_API_KEY,
                "base_url": settings.GOOGLE_BASE_URL or "https://generativelanguage.googleapis.com",
                "model": settings.GOOGLE_MODEL,
                "headers": {},
                "endpoint": f"/v1beta/models/{settings.GOOGLE_MODEL}:generateContent"
            }
        }
        return configs.get(self.provider, configs["claude"])

    def _build_payload(self, prompt: str, system_prompt: Optional[str] = None, temperature: float = 0.2) -> Dict[str, Any]:
        if self.provider == "claude":
            payload = {
                "model": self.config["model"],
                "max_tokens": 4096,
                "temperature": temperature,
                "messages": [{"role": "user", "content": prompt}]
            }
            if system_prompt:
                payload["system"] = system_prompt
            return payload
        elif self.provider == "gpt":
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            messages.append({"role": "user", "content": prompt})
            return {
                "model": self.config["model"],
                "messages": messages,
                "temperature": temperature,
                "max_tokens": 4096
            }
        elif self.provider == "gemini":
            parts = []
            if system_prompt:
                parts.append({"text": f"System: {system_prompt}\n\n"})
            parts.append({"text": prompt})
            return {
                "contents": [{"role": "user", "parts": parts}],
                "generationConfig": {"temperature": temperature, "maxOutputTokens": 4096}
            }
        return {}

    def _parse_response(self, response: Dict[str, Any]) -> str:
        if self.provider == "claude":
            return response["content"][0]["text"]
        elif self.provider == "gpt":
            return response["choices"][0]["message"]["content"]
        elif self.provider == "gemini":
            return response["candidates"][0]["content"]["parts"][0]["text"]
        return ""

    async def generate(self, prompt: str, system_prompt: Optional[str] = None, temperature: float = 0.2) -> str:
        url = f"{self.config['base_url']}{self.config['endpoint']}"
        payload = self._build_payload(prompt, system_prompt, temperature)
        headers = self.config["headers"]
        headers["Content-Type"] = "application/json"

        async with httpx.AsyncClient(timeout=60.0) as client:
            try:
                response = await client.post(url, json=payload, headers=headers)
                response.raise_for_status()
                data = response.json()
                return self._parse_response(data)
            except Exception as e:
                logger.error(f"LLM {self.provider} error: {e}")
                raise

    async def generate_json(self, prompt: str, system_prompt: Optional[str] = None, temperature: float = 0.2) -> Dict[str, Any]:
        json_prompt = prompt + "\n\nRespond ONLY with valid JSON. Do not include markdown formatting, code blocks, or any text outside the JSON object."
        response_text = await self.generate(json_prompt, system_prompt, temperature)
        # Clean up markdown code blocks if present
        text = response_text.strip()
        if text.startswith("```json"):
            text = text[7:]
        if text.startswith("```"):
            text = text[3:]
        if text.endswith("```"):
            text = text[:-3]
        text = text.strip()
        return json.loads(text)


class LLMRouter:
    def __init__(self):
        self.clients: Dict[str, LLMClient] = {
            "claude": LLMClient("claude"),
            "gpt": LLMClient("gpt"),
            "gemini": LLMClient("gemini")
        }
        self.fallback_order = ["claude", "gpt", "gemini"]

    async def generate(self, provider: str, prompt: str, system_prompt: Optional[str] = None, temperature: float = 0.2) -> str:
        client = self.clients.get(provider)
        if not client:
            raise ValueError(f"Unsupported provider: {provider}")
        return await client.generate(prompt, system_prompt, temperature)

    async def generate_json(self, provider: str, prompt: str, system_prompt: Optional[str] = None, temperature: float = 0.2) -> Dict[str, Any]:
        client = self.clients.get(provider)
        if not client:
            raise ValueError(f"Unsupported provider: {provider}")
        return await client.generate_json(prompt, system_prompt, temperature)

    async def generate_with_fallback(self, primary: str, prompt: str, system_prompt: Optional[str] = None) -> str:
        providers = [primary] + [p for p in self.fallback_order if p != primary]
        last_error = None
        for provider in providers:
            try:
                return await self.generate(provider, prompt, system_prompt)
            except Exception as e:
                logger.warning(f"Provider {provider} failed: {e}")
                last_error = e
        raise RuntimeError(f"All LLM providers failed. Last error: {last_error}")


llm_router = LLMRouter()
