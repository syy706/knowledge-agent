import json
from datetime import datetime

from knowledge_agent.llm.base import LLMProvider, parse_json_response
from knowledge_agent.storage.database import Database
from knowledge_agent.storage.markdown import MarkdownStore
from knowledge_agent.storage.models import Topic

SYSTEM_PROMPT = """You are a learning recommendation agent. Based on the user's current knowledge state, recommend next learning directions.

Respond with JSON:
{
  "recommendations": [
    {
      "topic": "topic-name",
      "reason": "why this is recommended",
      "resources": ["suggested resource 1", "suggested resource 2"]
    }
  ]
}

Focus on:
1. Topics with low mastery that are foundational
2. Natural next steps based on what's already learned
3. Trending or important topics in the domain
"""


def generate_recommendations(
    provider: LLMProvider,
    db: Database,
    store: MarkdownStore,
) -> str:
    # Build context from existing knowledge
    topics = db.list_topics()
    plans = db.list_plans()

    context_parts = []
    for plan in plans:
        steps = db.get_steps(plan.id)
        progress_list = db.get_progress_by_plan(plan.id)
        progress_map = {p.topic_id: p.mastery_level for p in progress_list}

        context_parts.append(f"Plan: {plan.goal}")
        for step in steps:
            context_parts.append(f"  - {step.title} [{step.status}]")

        for p in progress_list:
            topic = db.get_topic(p.topic_id)
            if topic:
                context_parts.append(f"  Topic: {topic.name} - mastery: {p.mastery_level*100:.0f}%")

    if not topics and not plans:
        context = "User has no existing knowledge base yet."
    else:
        context = "\n".join(context_parts) if context_parts else "No detailed progress yet."

    response = provider.chat([
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": f"Current knowledge state:\n{context}\n\nRecommend next steps."},
    ])

    data = parse_json_response(response)

    # Format output
    lines = ["# 学习推荐\n"]
    for i, rec in enumerate(data.get("recommendations", []), 1):
        lines.append(f"## {i}. {rec['topic']}")
        lines.append(f"**原因:** {rec['reason']}")
        if rec.get("resources"):
            lines.append("**推荐资源:**")
            for r in rec["resources"]:
                lines.append(f"  - {r}")
        lines.append("")

    result = "\n".join(lines)

    # Save recommendation
    today = datetime.now().strftime("%Y-%m-%d")
    store.write_recommendation(f"{today}-recommendations", result)

    return result
