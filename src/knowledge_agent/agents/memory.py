import json
from datetime import datetime

from knowledge_agent.llm.base import LLMProvider, parse_json_response
from knowledge_agent.storage.database import Database
from knowledge_agent.storage.markdown import MarkdownStore
from knowledge_agent.storage.models import Memory, Topic

SYSTEM_PROMPT = """You are a memory consolidation agent. Summarize the conversation into structured knowledge.

Respond with JSON:
{
  "summary": "One paragraph summary of what was discussed",
  "key_points": "Bullet-point key takeaways",
  "topic_name": "the main topic discussed"
}

If existing memory context is provided, MERGE the new information with the existing summary. Preserve existing key points and add new ones."""


def consolidate_memory(
    provider: LLMProvider,
    db: Database,
    store: MarkdownStore,
    messages: list[dict[str, str]],
    topic_name: str,
) -> int:
    # Get existing memory for context
    existing_context = ""
    topic = db.get_topic_by_name(topic_name)
    existing_memories = []
    if topic:
        existing_memories = db.get_memories_by_topic(topic.id)
        if existing_memories:
            existing_context = (
                f"\n\nExisting memory to merge with:\n"
                f"Summary: {existing_memories[0].summary}\n"
                f"Key points: {existing_memories[0].key_points}"
            )

    conversation = "\n".join(f"{m['role']}: {m['content']}" for m in messages)
    prompt = f"Conversation:\n{conversation}{existing_context}"

    response = provider.chat([
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": prompt},
    ])

    data = parse_json_response(response)

    # Ensure topic exists
    if not topic:
        topic_id = db.insert_topic(Topic(id=None, name=data.get("topic_name", topic_name), domain=""))
    else:
        topic_id = topic.id

    # Update or create memory
    if topic and existing_memories:
        mem = existing_memories[0]
        db.update_memory(mem.id, data["summary"], data["key_points"])
        mem_id = mem.id
    else:
        mem = Memory(
            id=None, topic_id=topic_id,
            summary=data["summary"],
            key_points=data["key_points"],
        )
        mem_id = db.insert_memory(mem)

    # Write markdown
    content = f"# Memory: {data.get('topic_name', topic_name)}\n\n"
    content += f"## Summary\n{data['summary']}\n\n"
    content += f"## Key Points\n{data['key_points']}\n"
    store.write_memory(f"memory-{mem_id}", content)

    return mem_id
