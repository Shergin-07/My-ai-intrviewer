from __future__ import annotations

import json
import time
from typing import Any, Dict, Type, TypeVar

from pydantic import BaseModel, ValidationError

T = TypeVar("T", bound=BaseModel)


class GroqServiceError(RuntimeError):
    pass


class GroqService:
    def __init__(self, api_key: str | None, model: str, timeout: int = 45):
        self.api_key = api_key
        self.model = model
        self.timeout = timeout
        self._client = None

    def is_configured(self) -> bool:
        return bool(self.api_key)

    def _get_client(self):
        if self._client is None:
            if not self.api_key:
                raise GroqServiceError(
                    "GROQ_API_KEY is not configured. Add it to .env or Streamlit secrets."
                )
            try:
                from groq import Groq
            except ImportError as exc:
                raise GroqServiceError("The Groq SDK is not installed.") from exc
            self._client = Groq(api_key=self.api_key, timeout=self.timeout)
        return self._client

    def chat(
        self,
        system_prompt: str,
        user_prompt: str,
        *,
        temperature: float = 0.2,
        max_tokens: int = 1800,
        json_mode: bool = True,
    ) -> str:
        client = self._get_client()
        last_error: Exception | None = None
        for attempt in range(2):
            try:
                kwargs: Dict[str, Any] = {
                    "model": self.model,
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt},
                    ],
                    "temperature": temperature,
                    "max_tokens": max_tokens,
                }
                if json_mode:
                    kwargs["response_format"] = {"type": "json_object"}
                response = client.chat.completions.create(**kwargs)
                return response.choices[0].message.content or ""
            except Exception as exc:
                last_error = exc
                text = str(exc).lower()
                if "429" in text or "rate" in text:
                    raise GroqServiceError(
                        "Groq rate limit reached. Wait briefly and try again."
                    ) from exc
                if attempt == 0:
                    time.sleep(0.5)
        raise GroqServiceError(
            "Groq is temporarily unavailable. Your session is preserved; please retry."
        ) from last_error

    def chat_json(self, system_prompt: str, user_prompt: str, model_cls: Type[T], **kwargs) -> T:
        raw = self.chat(system_prompt, user_prompt, **kwargs)
        try:
            data = json.loads(raw)
            return model_cls.model_validate(data)
        except (json.JSONDecodeError, ValidationError) as first_error:
            repair_prompt = (
                "Repair the previous response. Return only valid JSON that matches "
                f"this Pydantic schema: {model_cls.model_json_schema()}\n\n"
                f"Invalid response:\n{raw[:12000]}"
            )
            try:
                repaired = self.chat(
                    system_prompt,
                    repair_prompt,
                    temperature=0,
                    max_tokens=kwargs.get("max_tokens", 1800),
                )
                return model_cls.model_validate(json.loads(repaired))
            except (json.JSONDecodeError, ValidationError) as repair_error:
                raise GroqServiceError(
                    "The AI returned an invalid response. Please retry."
                ) from repair_error
            except Exception as exc:
                raise GroqServiceError(str(exc)) from exc
