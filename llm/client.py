from __future__ import annotations

from dataclasses import dataclass
import json
import os
import urllib.request
import urllib.error
from typing import Literal, Optional


@dataclass(frozen=True)
class LLMConfig:
    provider: Literal["stub", "openai_compatible"] = "stub"
    model: str = "gpt-4o-mini"
    temperature: float = 0.2
    base_url: str = "https://api.openai.com/v1"
    api_key_env: str = "OPENAI_API_KEY"
    user_agent: str = "MathSocrates/0.1 (+python-urllib)"


class LLMClient:
    """
    Wrapper minimal.
    - Provider "stub": réponse déterministe (tests offline)
    - Provider "openai_compatible": OpenAI / DeepSeek / Groq (endpoints compatibles OpenAI)
    """

    def __init__(self, config: LLMConfig | None = None):
        self.config = config or self.from_env()

    @staticmethod
    def from_env() -> LLMConfig:
        """
        Configuration par variables d'env (pas de secrets dans le code).

        Exemples:
          - OpenAI:  LLM_PROVIDER=openai  OPENAI_API_KEY=...  LLM_MODEL=gpt-4o-mini
          - DeepSeek (compatible): LLM_PROVIDER=deepseek  DEEPSEEK_API_KEY=...  LLM_BASE_URL=https://api.deepseek.com/v1
          - Groq (compatible):    LLM_PROVIDER=groq  GROQ_API_KEY=...  LLM_BASE_URL=https://api.groq.com/openai/v1
        """
        p = (os.getenv("LLM_PROVIDER") or "stub").strip().lower()
        model = (os.getenv("LLM_MODEL") or "gpt-4o-mini").strip()
        temperature = float(os.getenv("LLM_TEMPERATURE") or "0.2")

        if p in {"openai", "deepseek", "groq"}:
            # endpoints compatibles OpenAI
            api_key_env = {
                "openai": "OPENAI_API_KEY",
                "deepseek": "DEEPSEEK_API_KEY",
                "groq": "GROQ_API_KEY",
            }[p]
            base_url_default = {
                "openai": "https://api.openai.com/v1",
                # DeepSeek et Groq exposent une API OpenAI-compatible; URL configurable
                "deepseek": "https://api.deepseek.com/v1",
                "groq": "https://api.groq.com/openai/v1",
            }[p]
            base_url = (os.getenv("LLM_BASE_URL") or base_url_default).rstrip("/")
            user_agent = (os.getenv("LLM_USER_AGENT") or "MathSocrates/0.1 (+python-urllib)").strip()
            return LLMConfig(
                provider="openai_compatible",
                model=model,
                temperature=temperature,
                base_url=base_url,
                api_key_env=api_key_env,
                user_agent=user_agent,
            )

        user_agent = (os.getenv("LLM_USER_AGENT") or "MathSocrates/0.1 (+python-urllib)").strip()
        return LLMConfig(provider="stub", model=model, temperature=temperature, user_agent=user_agent)

    def generate(self, prompt: str) -> str:
        if self.config.provider == "stub":
            return (
                "D’accord. Avant de continuer, peux-tu expliquer ta démarche jusqu’ici "
                "et identifier l’étape où tu n’es pas sûr ?"
            )

        return self._openai_compatible_chat(prompt)

    def _openai_compatible_chat(self, prompt: str) -> str:
        api_key = os.getenv(self.config.api_key_env)
        if not api_key:
            raise RuntimeError(
                f"Missing API key env var: {self.config.api_key_env}. "
                "Configure LLM_PROVIDER + the matching *_API_KEY."
            )

        url = f"{self.config.base_url}/chat/completions"

        payload = {
            "model": self.config.model,
            "temperature": self.config.temperature,
            "messages": [
                {"role": "system", "content": "You are a strictly Socratic math tutor. Never give full solutions."},
                {"role": "user", "content": prompt},
            ],
        }

        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "Accept": "application/json",
                "User-Agent": self.config.user_agent,
                "Authorization": f"Bearer {api_key}",
            },
            method="POST",
        )

        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                raw = resp.read().decode("utf-8")
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", errors="replace")
            raise RuntimeError(f"LLM HTTP {e.code}: {body}") from e
        except Exception as e:
            raise RuntimeError(f"LLM request failed: {e}") from e

        data = json.loads(raw)
        return (
            data.get("choices", [{}])[0]
            .get("message", {})
            .get("content", "")
        ) or ""

