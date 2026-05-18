from knowledge_agent.llm.base import LLMProvider

SYSTEM_PROMPT = """You are an intent classifier for a knowledge management agent.
Classify the user's message into exactly one of these intents:
- planner: User wants to create or modify a learning plan
- chat: User wants to discuss or learn about a topic
- query: User wants to check their learning progress
- recommender: User wants recommendations for what to study next

Respond with ONLY the intent name, nothing else."""


def classify_intent(provider: LLMProvider, user_message: str) -> str:
    response = provider.chat([
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_message},
    ])
    intent = response.content.strip().lower()
    valid = {"planner", "chat", "query", "recommender"}
    if intent not in valid:
        return "chat"  # default fallback
    return intent
