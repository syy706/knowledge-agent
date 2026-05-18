import json
import re
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Optional


@dataclass
class ToolDef:
    name: str
    description: str
    parameters: dict[str, Any]


@dataclass
class ToolCall:
    name: str
    arguments: dict[str, Any]


@dataclass
class LLMResponse:
    content: str
    tool_calls: list[ToolCall] = field(default_factory=list)
    raw: Any = None


def parse_json_response(response: LLMResponse) -> dict:
    """Extract JSON from LLM response, handling markdown code blocks and empty content."""
    if not response.content or not response.content.strip():
        raise ValueError(f"LLM returned empty response. tool_calls={response.tool_calls}")

    text = response.content.strip()

    # Try to extract from markdown code block
    match = re.search(r"```(?:json)?\s*\n?(.*?)```", text, re.DOTALL)
    if match:
        text = match.group(1).strip()

    return json.loads(text)


class LLMProvider(ABC):
    @abstractmethod
    def chat(
        self,
        messages: list[dict[str, str]],
        tools: Optional[list[ToolDef]] = None,
    ) -> LLMResponse:
        ...
