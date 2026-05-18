import pytest
from unittest.mock import MagicMock, patch
from knowledge_agent.agents.recommender import generate_recommendations
from knowledge_agent.llm.base import LLMResponse
from knowledge_agent.storage.database import Database
from knowledge_agent.storage.markdown import MarkdownStore
from knowledge_agent.storage.models import Topic, Progress, Plan


@pytest.fixture
def deps(tmp_path):
    db = Database(str(tmp_path / "test.db"))
    store = MarkdownStore(str(tmp_path / "kb"))
    return db, store


def test_generate_recommendations(deps):
    db, store = deps
    plan_id = db.insert_plan(Plan(id=None, goal="Learn Java"))
    t1 = db.insert_topic(Topic(id=None, name="collections", domain="java"))
    t2 = db.insert_topic(Topic(id=None, name="concurrency", domain="java"))
    db.insert_progress(Progress(id=None, topic_id=t1, plan_id=plan_id, mastery_level=0.9))
    db.insert_progress(Progress(id=None, topic_id=t2, plan_id=plan_id, mastery_level=0.3))

    mock_provider = MagicMock()
    mock_provider.chat.return_value = LLMResponse(
        content='{"recommendations": [{"topic": "concurrency", "reason": "Low mastery, foundational for Java", "resources": ["Java Concurrency in Practice"]}, {"topic": "streams", "reason": "Natural next step after collections", "resources": ["Baeldung streams guide"]}]}'
    )

    result = generate_recommendations(mock_provider, db, store)
    assert "concurrency" in result.lower()
    assert "streams" in result.lower() or "推荐" in result
