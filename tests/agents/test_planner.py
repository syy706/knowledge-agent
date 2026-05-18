import pytest
from unittest.mock import MagicMock
from knowledge_agent.agents.planner import generate_plan
from knowledge_agent.llm.base import LLMResponse
from knowledge_agent.storage.database import Database
from knowledge_agent.storage.markdown import MarkdownStore


@pytest.fixture
def deps(tmp_path):
    db = Database(str(tmp_path / "test.db"))
    store = MarkdownStore(str(tmp_path / "kb"))
    return db, store


def test_generate_plan(deps):
    db, store = deps
    mock_provider = MagicMock()
    mock_provider.chat.return_value = LLMResponse(
        content='{"goal": "Learn Java", "steps": [{"title": "Basics", "description": "Variables and types"}, {"title": "OOP", "description": "Classes and objects"}]}'
    )

    plan_id = generate_plan(mock_provider, db, store, "Learn Java from scratch")
    assert plan_id > 0

    plan = db.get_plan(plan_id)
    assert plan.goal == "Learn Java"

    steps = db.get_steps(plan_id)
    assert len(steps) == 2
    assert steps[0].title == "Basics"

    # Check markdown file was created
    content = store.read_plan(f"plan-{plan_id}")
    assert "Learn Java" in content


def test_generate_plan_creates_topics(deps):
    db, store = deps
    mock_provider = MagicMock()
    mock_provider.chat.return_value = LLMResponse(
        content='{"goal": "Learn Python", "steps": [{"title": "Basics", "description": "Syntax"}], "topics": ["python-basics"]}'
    )

    generate_plan(mock_provider, db, store, "Learn Python")
    topic = db.get_topic_by_name("python-basics")
    assert topic is not None
