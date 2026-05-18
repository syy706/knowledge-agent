import json
import pytest
from unittest.mock import MagicMock
from knowledge_agent.agents.graph import build_graph
from knowledge_agent.agents.state import AgentState
from knowledge_agent.llm.base import LLMResponse
from knowledge_agent.storage.database import Database
from knowledge_agent.storage.markdown import MarkdownStore


@pytest.fixture
def deps(tmp_path):
    db = Database(str(tmp_path / "test.db"))
    store = MarkdownStore(str(tmp_path / "kb"))
    return db, store


def test_build_graph_returns_compiled_graph(deps):
    db, store = deps
    mock_provider = MagicMock()
    graph = build_graph(mock_provider, db, store)
    assert graph is not None


def test_graph_routes_to_chat(deps):
    db, store = deps
    mock_provider = MagicMock()
    mock_provider.chat.side_effect = [
        LLMResponse(content="chat"),  # router
        LLMResponse(content="Java GC is..."),  # chat response
        LLMResponse(content=json.dumps({  # memory consolidation
            "summary": "Discussed Java GC",
            "key_points": "- Garbage collection basics",
            "topic_name": "Java",
        })),
    ]
    graph = build_graph(mock_provider, db, store)
    result = graph.invoke(AgentState(messages=[{"role": "user", "content": "What is GC?"}]))
    assert result["intent"] == "chat"
    assert "GC" in result["response"]
