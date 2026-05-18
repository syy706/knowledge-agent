from knowledge_agent.storage.database import Database


def build_progress_report(db: Database) -> str:
    plans = db.list_plans()
    if not plans:
        return "目前没有学习计划。输入你的学习目标来创建一个吧！"

    status_icons = {"done": "✅", "in_progress": "🔄", "pending": "⬜"}
    lines = []

    for plan in plans:
        steps = db.get_steps(plan.id)
        progress_list = db.get_progress_by_plan(plan.id)
        progress_map = {p.topic_id: p.mastery_level for p in progress_list}

        done_count = sum(1 for s in steps if s.status == "done")
        total = len(steps)
        pct = (done_count / total * 100) if total > 0 else 0

        lines.append(f"## {plan.goal}")
        lines.append(f"进度: {done_count}/{total} ({pct:.0f}%)\n")

        for step in steps:
            icon = status_icons.get(step.status, "⬜")
            lines.append(f"  {icon} {step.title}")
            if step.status == "in_progress":
                lines.append(f"     ↳ {step.description}")
        lines.append("")

        if progress_list:
            lines.append("掌握程度:")
            for p in progress_list:
                topic = db.get_topic(p.topic_id)
                if topic:
                    bar = "█" * int(p.mastery_level * 10) + "░" * (10 - int(p.mastery_level * 10))
                    lines.append(f"  {topic.name}: [{bar}] {p.mastery_level*100:.0f}%")
            lines.append("")

    return "\n".join(lines)
