import pytest
from pathlib import Path
from knowledge_agent.storage.markdown import MarkdownStore


@pytest.fixture
def store(tmp_path):
    return MarkdownStore(str(tmp_path / "kb"))


def test_creates_directory_structure(store):
    assert (store.base_path / "plans").exists()
    assert (store.base_path / "topics").exists()
    assert (store.base_path / "memories").exists()
    assert (store.base_path / "recommendations").exists()


def test_write_and_read_plan(store):
    store.write_plan("java-learning", "# Java Learning Plan\n\n## Step 1: Basics\nLearn variables.")
    content = store.read_plan("java-learning")
    assert "Java Learning Plan" in content
    assert "Step 1" in content


def test_write_plan_with_wikilinks(store):
    store.write_plan("java-learning", "Learn [[collections]] and [[concurrency]].")
    content = store.read_plan("java-learning")
    assert "[[collections]]" in content


def test_write_and_read_topic(store):
    store.write_topic("java", "collections", "# Collections\n\nSee [[generics]].")
    content = store.read_topic("java", "collections")
    assert "Collections" in content
    assert "[[generics]]" in content


def test_write_and_read_memory(store):
    store.write_memory("2026-05-14-gc-discussion", "# GC Discussion\n\nKey: G1 is default.")
    content = store.read_memory("2026-05-14-gc-discussion")
    assert "G1" in content


def test_write_and_read_recommendation(store):
    store.write_recommendation("2026-05-14-next", "# Recommended\n\nStudy ZGC.")
    content = store.read_recommendation("2026-05-14-next")
    assert "ZGC" in content


def test_list_topics(store):
    store.write_topic("java", "collections", "content")
    store.write_topic("java", "concurrency", "content")
    store.write_topic("python", "asyncio", "content")
    topics = store.list_topics()
    assert len(topics) == 3


def test_list_topics_by_domain(store):
    store.write_topic("java", "collections", "content")
    store.write_topic("python", "asyncio", "content")
    topics = store.list_topics(domain="java")
    assert len(topics) == 1


def test_extract_wikilinks(store):
    links = store.extract_wikilinks("Learn [[collections]] and [[generics]] and [[concurrency]].")
    assert links == ["collections", "generics", "concurrency"]


def test_update_topic_content(store):
    store.write_topic("java", "gc", "# GC\nOld content.")
    store.write_topic("java", "gc", "# GC\nOld content.\n\n## New\nUpdated.")
    content = store.read_topic("java", "gc")
    assert "Updated" in content
