"""Integration test: full flow without real LLM calls."""
import pytest
from unittest.mock import MagicMock
from knowledge_agent.agents.graph import build_graph
from knowledge_agent.agents.state import AgentState
from knowledge_agent.llm.base import LLMResponse
from knowledge_agent.storage.database import Database
from knowledge_agent.storage.markdown import MarkdownStore


@pytest.fixture
def full_deps(tmp_path):
    db = Database(str(tmp_path / "test.db"))
    store = MarkdownStore(str(tmp_path / "kb"))
    return db, store


def test_full_planner_flow(full_deps):
    db, store = full_deps
    mock_provider = MagicMock()
    mock_provider.chat.side_effect = [
        LLMResponse(content="planner"),  # router
        LLMResponse(content='{"goal": "Learn Java", "steps": [{"title": "Basics", "description": "Syntax"}], "topics": ["java-basics"]}'),  # planner
    ]

    graph = build_graph(mock_provider, db, store)
    result = graph.invoke(AgentState(messages=[{"role": "user", "content": "我想学 Java"}]))

    assert result["intent"] == "planner"
    assert result["plan_id"] > 0
    assert "计划" in result["response"]

    # Verify data persisted
    plan = db.get_plan(result["plan_id"])
    assert plan is not None
    assert "Java" in plan.goal


def test_full_chat_flow(full_deps):
    db, store = full_deps
    mock_provider = MagicMock()
    mock_provider.chat.side_effect = [
        LLMResponse(content="chat"),  # router
        LLMResponse(content="GC is garbage collection..."),  # chat
        LLMResponse(content='{"summary": "Discussed GC", "key_points": "G1, ZGC", "topic_name": "gc"}'),  # memory
    ]

    graph = build_graph(mock_provider, db, store)
    result = graph.invoke(AgentState(messages=[{"role": "user", "content": "什么是 GC?"}]))

    assert result["intent"] == "chat"
    assert "GC" in result["response"]

    # Memory should be created
    topic = db.get_topic_by_name("gc")
    assert topic is not None
    memories = db.get_memories_by_topic(topic.id)
    assert len(memories) == 1


def test_full_query_flow(full_deps):
    db, store = full_deps
    # Pre-populate data
    from knowledge_agent.storage.models import Plan, PlanStep
    plan_id = db.insert_plan(Plan(id=None, goal="Learn Python"))
    db.insert_step(PlanStep(id=None, plan_id=plan_id, title="Basics", description="Syntax", status="done", order=0))

    mock_provider = MagicMock()
    mock_provider.chat.return_value = LLMResponse(content="query")

    graph = build_graph(mock_provider, db, store)
    result = graph.invoke(AgentState(messages=[{"role": "user", "content": "我学到哪了？"}]))

    assert result["intent"] == "query"
    assert "Python" in result["response"]
