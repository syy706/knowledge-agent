from typing import Optional

import anthropic

from knowledge_agent.llm.base import LLMProvider, LLMResponse, ToolCall, ToolDef


class ClaudeProvider(LLMProvider):
    def __init__(self, api_key: str, model: str = "claude-sonnet-4-20250514", base_url: Optional[str] = None):
        kwargs = {"api_key": api_key}
        if base_url:
            kwargs["base_url"] = base_url
        self.client = anthropic.Anthropic(**kwargs)
        self.model = model

    def chat(
        self,
        messages: list[dict[str, str]],
        tools: Optional[list[ToolDef]] = None,
    ) -> LLMResponse:
        kwargs = {"model": self.model, "max_tokens": 4096, "messages": messages}
        if tools:
            kwargs["tools"] = [
                {"name": t.name, "description": t.description, "input_schema": t.parameters}
                for t in tools
            ]
        response = self.client.messages.create(**kwargs)

        content = ""
        tool_calls = []
        for block in response.content:
            if block.type == "text":
                content += block.text
            elif block.type == "tool_use":
                tool_calls.append(ToolCall(name=block.name, arguments=block.input))

        return LLMResponse(content=content, tool_calls=tool_calls, raw=response)
