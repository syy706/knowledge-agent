import json
from datetime import datetime

from knowledge_agent.llm.base import LLMProvider, parse_json_response
from knowledge_agent.storage.database import Database
from knowledge_agent.storage.markdown import MarkdownStore
from knowledge_agent.storage.models import Plan, PlanStep, Topic

SYSTEM_PROMPT = """You are a learning plan generator. Given a learning goal, create a structured plan.

Respond with JSON in this exact format:
{
  "goal": "short goal name",
  "steps": [
    {"title": "Step title", "description": "What to learn"},
    ...
  ],
  "topics": ["topic-name-1", "topic-name-2"]
}

Keep steps focused and ordered from basics to advanced. 3-7 steps is ideal."""


def generate_plan(
    provider: LLMProvider,
    db: Database,
    store: MarkdownStore,
    user_goal: str,
) -> int:
    response = provider.chat([
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_goal},
    ])

    data = parse_json_response(response)
    plan = Plan(id=None, goal=data["goal"])
    plan_id = db.insert_plan(plan)

    for i, step_data in enumerate(data["steps"]):
        step = PlanStep(
            id=None, plan_id=plan_id,
            title=step_data["title"],
            description=step_data["description"],
            order=i,
        )
        db.insert_step(step)

    for topic_name in data.get("topics", []):
        existing = db.get_topic_by_name(topic_name)
        if not existing:
            db.insert_topic(Topic(id=None, name=topic_name, domain=data["goal"]))

    # Write plan as markdown
    md_lines = [f"# {data['goal']}\n"]
    for i, step_data in enumerate(data["steps"]):
        md_lines.append(f"## Step {i+1}: {step_data['title']}\n")
        md_lines.append(f"{step_data['description']}\n")
    for topic_name in data.get("topics", []):
        md_lines.append(f"- Related: [[{topic_name}]]")
    store.write_plan(f"plan-{plan_id}", "\n".join(md_lines))

    return plan_id
