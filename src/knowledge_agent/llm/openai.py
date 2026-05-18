import json
import logging
from typing import Optional

import openai

from knowledge_agent.llm.base import LLMProvider, LLMResponse, ToolCall, ToolDef

logger = logging.getLogger(__name__)


class OpenAIProvider(LLMProvider):
    def __init__(
        self,
        api_key: str,
        model: str = "gpt-4o",
        base_url: Optional[str] = None,
    ):
        kwargs = {"api_key": api_key}
        if base_url:
            kwargs["base_url"] = base_url
        logger.info(f"Initializing OpenAI provider: model={model}, base_url={base_url}")
        self.client = openai.OpenAI(**kwargs)
        self.model = model

    def chat(
        self,
        messages: list[dict[str, str]],
        tools: Optional[list[ToolDef]] = None,
    ) -> LLMResponse:
        kwargs = {"model": self.model, "messages": messages}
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
        logger.debug(f"Calling LLM: model={self.model}, messages={len(messages)}")
        try:
            response = self.client.chat.completions.create(**kwargs)
        except openai.AuthenticationError as e:
            logger.error(f"Authentication failed: {e}")
            raise
        except openai.APIError as e:
            logger.error(f"API error: {e}")
            raise
        choice = response.choices[0]

        content = choice.message.content or ""
        tool_calls = []
        if choice.message.tool_calls:
            for tc in choice.message.tool_calls:
                tool_calls.append(
                    ToolCall(name=tc.function.name, arguments=json.loads(tc.function.arguments))
                )

        logger.debug(f"LLM response: {len(content)} chars")
        return LLMResponse(content=content, tool_calls=tool_calls, raw=response)
