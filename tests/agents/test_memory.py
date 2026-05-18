import pytest
from unittest.mock import MagicMock
from knowledge_agent.agents.memory import consolidate_memory
from knowledge_agent.llm.base import LLMResponse
from knowledge_agent.storage.database import Database
from knowledge_agent.storage.markdown import MarkdownStore
from knowledge_agent.storage.models import Topic, Memory


@pytest.fixture
def deps(tmp_path):
    db = Database(str(tmp_path / "test.db"))
    store = MarkdownStore(str(tmp_path / "kb"))
    return db, store


def test_consolidate_new_memory(deps):
    db, store = deps
    topic_id = db.insert_topic(Topic(id=None, name="gc", domain="java"))

    mock_provider = MagicMock()
    mock_provider.chat.return_value = LLMResponse(
        content='{"summary": "Discussed Java GC mechanisms", "key_points": "G1 is default, ZGC for low latency", "topic_name": "gc"}'
    )

    messages = [
        {"role": "user", "content": "What is G1 GC?"},
        {"role": "assistant", "content": "G1 is the default garbage collector..."},
    ]

    mem_id = consolidate_memory(mock_provider, db, store, messages, topic_name="gc")
    assert mem_id > 0

    memories = db.get_memories_by_topic(topic_id)
    assert len(memories) == 1
    assert "GC" in memories[0].summary

    # Check markdown file was created
    content = store.read_memory(f"memory-{mem_id}")
    assert "GC" in content


def test_consolidate_updates_existing_memory(deps):
    db, store = deps
    topic_id = db.insert_topic(Topic(id=None, name="gc", domain="java"))
    existing_id = db.insert_memory(Memory(
        id=None, topic_id=topic_id,
        summary="Old GC summary",
        key_points="G1 basics",
    ))

    mock_provider = MagicMock()
    mock_provider.chat.return_value = LLMResponse(
        content='{"summary": "Old GC summary + ZGC details", "key_points": "G1 basics, ZGC low latency", "topic_name": "gc"}'
    )

    messages = [{"role": "user", "content": "Tell me about ZGC"}]
    mem_id = consolidate_memory(mock_provider, db, store, messages, topic_name="gc")
    assert mem_id == existing_id  # updates existing

    memories = db.get_memories_by_topic(topic_id)
    assert "ZGC" in memories[0].summary
