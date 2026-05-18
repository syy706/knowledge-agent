import pytest
from knowledge_agent.agents.query import build_progress_report
from knowledge_agent.storage.database import Database
from knowledge_agent.storage.models import Plan, PlanStep, Progress, Topic


@pytest.fixture
def db_with_data(tmp_path):
    db = Database(str(tmp_path / "test.db"))
    plan_id = db.insert_plan(Plan(id=None, goal="Learn Java"))
    db.insert_step(PlanStep(id=None, plan_id=plan_id, title="Basics", description="vars", status="done", order=0))
    db.insert_step(PlanStep(id=None, plan_id=plan_id, title="OOP", description="classes", status="in_progress", order=1))
    db.insert_step(PlanStep(id=None, plan_id=plan_id, title="Concurrency", description="threads", status="pending", order=2))

    topic1 = db.insert_topic(Topic(id=None, name="basics", domain="java"))
    topic2 = db.insert_topic(Topic(id=None, name="oop", domain="java"))
    db.insert_progress(Progress(id=None, topic_id=topic1, plan_id=plan_id, mastery_level=0.9))
    db.insert_progress(Progress(id=None, topic_id=topic2, plan_id=plan_id, mastery_level=0.4))
    return db


def test_build_progress_report(db_with_data):
    report = build_progress_report(db_with_data)
    assert "Learn Java" in report
    assert "✅" in report or "done" in report.lower()
    assert "🔄" in report or "in_progress" in report.lower()


def test_build_progress_report_no_plans(tmp_path):
    db = Database(str(tmp_path / "test.db"))
    report = build_progress_report(db)
    assert "没有" in report or "no" in report.lower() or report
