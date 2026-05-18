"""Anthropic protocol provider - supports both SDK and raw HTTP (curl)."""

import json
import logging
from typing import Any, Optional

import httpx

from knowledge_agent.llm.base import LLMProvider, LLMResponse, ToolCall, ToolDef

logger = logging.getLogger(__name__)

DEFAULT_BASE_URL = "https://api.anthropic.com"


class AnthropicSDKProvider(LLMProvider):
    """Anthropic protocol via official SDK."""

    def __init__(self, api_key: str, model: str, base_url: Optional[str] = None):
        import anthropic

        kwargs = {"api_key": api_key}
        if base_url:
            kwargs["base_url"] = base_url
        logger.info(f"Anthropic SDK: model={model}, base_url={base_url or DEFAULT_BASE_URL}")
        self.client = anthropic.Anthropic(**kwargs)
        self.model = model

    def chat(
        self,
        messages: list[dict[str, str]],
        tools: Optional[list[ToolDef]] = None,
    ) -> LLMResponse:
        kwargs: dict[str, Any] = {
            "model": self.model,
            "max_tokens": 4096,
            "messages": messages,
        }
        if tools:
            kwargs["tools"] = [
                {"name": t.name, "description": t.description, "input_schema": t.parameters}
                for t in tools
            ]
        logger.debug(f"Anthropic SDK call: model={self.model}, messages={len(messages)}")
        try:
            response = self.client.messages.create(**kwargs)
        except Exception as e:
            logger.error(f"Anthropic SDK error: {e}")
            raise

        content = ""
        tool_calls = []
        for block in response.content:
            if block.type == "text":
                content += block.text
            elif block.type == "tool_use":
                tool_calls.append(ToolCall(name=block.name, arguments=block.input))
        return LLMResponse(content=content, tool_calls=tool_calls, raw=response)


class AnthropicCurlProvider(LLMProvider):
    """Anthropic protocol via raw HTTP (curl-style)."""

    def __init__(self, api_key: str, model: str, base_url: Optional[str] = None):
        self.api_key = api_key
        self.model = model
        self.base_url = (base_url or DEFAULT_BASE_URL).rstrip("/")
        logger.info(f"Anthropic curl: model={model}, base_url={self.base_url}")

    def chat(
        self,
        messages: list[dict[str, str]],
        tools: Optional[list[ToolDef]] = None,
    ) -> LLMResponse:
        url = f"{self.base_url}/v1/messages"
        headers = {
            "api-key": self.api_key,
            "Content-Type": "application/json",
        }
        body: dict[str, Any] = {
            "model": self.model,
            "max_tokens": 4096,
            "messages": messages,
        }
        if tools:
            body["tools"] = [
                {"name": t.name, "description": t.description, "input_schema": t.parameters}
                for t in tools
            ]

        logger.debug(f"Anthropic curl POST: {url}")
        try:
            resp = httpx.post(url, headers=headers, json=body, timeout=60.0)
            resp.raise_for_status()
        except httpx.HTTPStatusError as e:
            logger.error(f"Anthropic curl HTTP {e.response.status_code}: {e.response.text}")
            raise
        except Exception as e:
            logger.error(f"Anthropic curl error: {e}")
            raise

        data = resp.json()
        content = ""
        tool_calls = []
        for block in data.get("content", []):
            if block["type"] == "text":
                content += block["text"]
            elif block["type"] == "tool_use":
                tool_calls.append(ToolCall(name=block["name"], arguments=block["input"]))
        return LLMResponse(content=content, tool_calls=tool_calls, raw=data)
