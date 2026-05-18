import pytest
from knowledge_agent.storage.database import Database
from knowledge_agent.storage.models import Topic, Plan, PlanStep, Memory, Progress


@pytest.fixture
def db(tmp_path):
    return Database(str(tmp_path / "test.db"))


def test_create_tables(db):
    """Tables should be created on init."""
    db.close()


def test_insert_and_get_topic(db):
    topic = Topic(id=None, name="collections", domain="java")
    topic_id = db.insert_topic(topic)
    assert topic_id > 0

    fetched = db.get_topic(topic_id)
    assert fetched is not None
    assert fetched.name == "collections"
    assert fetched.domain == "java"


def test_get_topic_by_name(db):
    db.insert_topic(Topic(id=None, name="concurrency", domain="java"))
    result = db.get_topic_by_name("concurrency")
    assert result is not None
    assert result.name == "concurrency"


def test_list_topics(db):
    db.insert_topic(Topic(id=None, name="a", domain="java"))
    db.insert_topic(Topic(id=None, name="b", domain="python"))
    topics = db.list_topics()
    assert len(topics) == 2


def test_list_topics_by_domain(db):
    db.insert_topic(Topic(id=None, name="a", domain="java"))
    db.insert_topic(Topic(id=None, name="b", domain="python"))
    topics = db.list_topics(domain="java")
    assert len(topics) == 1


def test_insert_topic_relation(db):
    t1 = db.insert_topic(Topic(id=None, name="collections", domain="java"))
    t2 = db.insert_topic(Topic(id=None, name="generics", domain="java"))
    db.insert_relation(t1, t2, "depends_on")
    relations = db.get_relations(t1)
    assert len(relations) == 1
    assert relations[0].target_id == t2


def test_insert_and_get_plan(db):
    plan = Plan(id=None, goal="Learn Java")
    plan_id = db.insert_plan(plan)
    assert plan_id > 0

    fetched = db.get_plan(plan_id)
    assert fetched.goal == "Learn Java"


def test_insert_plan_steps(db):
    plan_id = db.insert_plan(Plan(id=None, goal="Learn Java"))
    db.insert_step(PlanStep(id=None, plan_id=plan_id, title="Basics", description="vars", order=0))
    db.insert_step(PlanStep(id=None, plan_id=plan_id, title="OOP", description="classes", order=1))
    steps = db.get_steps(plan_id)
    assert len(steps) == 2
    assert steps[0].order == 0


def test_update_step_status(db):
    plan_id = db.insert_plan(Plan(id=None, goal="Learn Java"))
    step_id = db.insert_step(PlanStep(id=None, plan_id=plan_id, title="Basics", description="vars", order=0))
    db.update_step_status(step_id, "done")
    steps = db.get_steps(plan_id)
    assert steps[0].status == "done"


def test_insert_and_get_memory(db):
    topic_id = db.insert_topic(Topic(id=None, name="gc", domain="java"))
    mem = Memory(id=None, topic_id=topic_id, summary="Discussed G1 GC", key_points="region-based")
    mem_id = db.insert_memory(mem)
    assert mem_id > 0

    memories = db.get_memories_by_topic(topic_id)
    assert len(memories) == 1
    assert "G1" in memories[0].summary


def test_update_memory(db):
    topic_id = db.insert_topic(Topic(id=None, name="gc", domain="java"))
    mem_id = db.insert_memory(Memory(id=None, topic_id=topic_id, summary="Old"))
    db.update_memory(mem_id, summary="Old + New info", key_points="G1, ZGC")
    memories = db.get_memories_by_topic(topic_id)
    assert "New info" in memories[0].summary


def test_insert_and_get_progress(db):
    topic_id = db.insert_topic(Topic(id=None, name="gc", domain="java"))
    plan_id = db.insert_plan(Plan(id=None, goal="Learn Java"))
    prog = Progress(id=None, topic_id=topic_id, plan_id=plan_id, mastery_level=0.7)
    db.insert_progress(prog)

    progress_list = db.get_progress_by_plan(plan_id)
    assert len(progress_list) == 1
    assert progress_list[0].mastery_level == 0.7
