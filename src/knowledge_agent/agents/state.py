from dataclasses import dataclass, field
from typing import Any, Optional


@dataclass
class AgentState:
    messages: list[dict[str, str]] = field(default_factory=list)
    intent: Optional[str] = None
    plan_id: Optional[int] = None
    topic_id: Optional[int] = None
    memories: list[Any] = field(default_factory=list)
    search_results: list[Any] = field(default_factory=list)
    response: str = ""
