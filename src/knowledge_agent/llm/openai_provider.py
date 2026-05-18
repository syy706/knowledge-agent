"""OpenAI protocol provider - supports both SDK and raw HTTP (curl)."""

import json
import logging
from typing import Any, Optional

import httpx

from knowledge_agent.llm.base import LLMProvider, LLMResponse, ToolCall, ToolDef

logger = logging.getLogger(__name__)

DEFAULT_BASE_URL = "https://api.openai.com/v1"


class OpenAISDKProvider(LLMProvider):
    """OpenAI protocol via official SDK."""

    def __init__(self, api_key: str, model: str, base_url: Optional[str] = None):
        import openai

        kwargs = {"api_key": api_key}
        if base_url:
            kwargs["base_url"] = base_url
        logger.info(f"OpenAI SDK: model={model}, base_url={base_url or DEFAULT_BASE_URL}")
        self.client = openai.OpenAI(**kwargs)
        self.model = model

    def chat(
        self,
        messages: list[dict[str, str]],
        tools: Optional[list[ToolDef]] = None,
    ) -> LLMResponse:
        kwargs: dict[str, Any] = {"model": self.model, "messages": messages}
        if tools:
            kwargs["tools"] = [
                {
                    "type": "function",
                    "function": {
                        "name": t.name,
                        "description": t.description,
                        "parameters": t.parameters,
                    },
                }
                for t in tools
            ]
        logger.debug(f"OpenAI SDK call: model={self.model}, messages={len(messages)}")
        try:
            response = self.client.chat.completions.create(**kwargs)
        except Exception as e:
            logger.error(f"OpenAI SDK error: {e}")
            raise

        choice = response.choices[0]
        content = choice.message.content or ""
        logger.debug(f"OpenAI SDK response: content={content!r}, finish_reason={choice.finish_reason}")
        tool_calls = []
        if choice.message.tool_calls:
            for tc in choice.message.tool_calls:
                tool_calls.append(
                    ToolCall(name=tc.function.name, arguments=json.loads(tc.function.arguments))
                )
        return LLMResponse(content=content, tool_calls=tool_calls, raw=response)


class OpenAICurlProvider(LLMProvider):
    """OpenAI protocol via raw HTTP (curl-style)."""

    def __init__(self, api_key: str, model: str, base_url: Optional[str] = None):
        self.api_key = api_key
        self.model = model
        self.base_url = (base_url or DEFAULT_BASE_URL).rstrip("/")
        logger.info(f"OpenAI curl: model={model}, base_url={self.base_url}")

    def chat(
        self,
        messages: list[dict[str, str]],
        tools: Optional[list[ToolDef]] = None,
    ) -> LLMResponse:
        url = f"{self.base_url}/chat/completions"
        headers = {
            "api-key": self.api_key,
            "Content-Type": "application/json",
        }
        body: dict[str, Any] = {"model": self.model, "messages": messages}
        if tools:
            body["tools"] = [
                {
                    "type": "function",
                    "function": {
                        "name": t.name,
                        "description": t.description,
                        "parameters": t.parameters,
                    },
                }
                for t in tools
            ]

        logger.debug(f"OpenAI curl POST: {url}")
        try:
            resp = httpx.post(url, headers=headers, json=body, timeout=60.0)
            resp.raise_for_status()
        except httpx.HTTPStatusError as e:
            logger.error(f"OpenAI curl HTTP {e.response.status_code}: {e.response.text}")
            raise
        except Exception as e:
            logger.error(f"OpenAI curl error: {e}")
            raise

        data = resp.json()
        choice = data["choices"][0]
        message = choice["message"]
        content = message.get("content") or ""
        tool_calls = []
        for tc in message.get("tool_calls") or []:
            tool_calls.append(
                ToolCall(name=tc["function"]["name"], arguments=json.loads(tc["function"]["arguments"]))
            )
        return LLMResponse(content=content, tool_calls=tool_calls, raw=data)
