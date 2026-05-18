from datetime import datetime
from knowledge_agent.storage.models import Topic, Plan, PlanStep, Memory, Progress


def test_topic_creation():
    t = Topic(id=1, name="collections", domain="java", status="active",
              created_at=datetime.now(), updated_at=datetime.now())
    assert t.name == "collections"
    assert t.domain == "java"


def test_plan_creation():
    p = Plan(id=1, goal="Learn Java", status="active",
             created_at=datetime.now(), updated_at=datetime.now())
    assert p.goal == "Learn Java"


def test_plan_step_ordering():
    steps = [
        PlanStep(id=1, plan_id=1, title="Basics", description="Learn basics",
                 status="pending", order=1),
        PlanStep(id=2, plan_id=1, title="Advanced", description="Learn advanced",
                 status="pending", order=0),
    ]
    sorted_steps = sorted(steps, key=lambda s: s.order)
    assert sorted_steps[0].title == "Advanced"


def test_memory_creation():
    m = Memory(id=1, topic_id=1, summary="Discussed GC",
               key_points="G1, ZGC", created_at=datetime.now(),
               updated_at=datetime.now())
    assert m.summary == "Discussed GC"


def test_progress_creation():
    p = Progress(id=1, topic_id=1, plan_id=1, mastery_level=0.5,
                 last_reviewed=datetime.now())
    assert p.mastery_level == 0.5
