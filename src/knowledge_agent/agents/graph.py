from langgraph.graph import StateGraph, END

from knowledge_agent.agents.state import AgentState
from knowledge_agent.agents.router import classify_intent
from knowledge_agent.agents.planner import generate_plan
from knowledge_agent.agents.memory import consolidate_memory
from knowledge_agent.agents.query import build_progress_report
from knowledge_agent.agents.recommender import generate_recommendations
from knowledge_agent.llm.base import LLMProvider
from knowledge_agent.storage.database import Database
from knowledge_agent.storage.markdown import MarkdownStore


def build_graph(provider: LLMProvider, db: Database, store: MarkdownStore):
    def route(state: AgentState) -> AgentState:
        user_msg = state.messages[-1]["content"] if state.messages else ""
        state.intent = classify_intent(provider, user_msg)
        return state

    def planner_node(state: AgentState) -> AgentState:
        user_msg = state.messages[-1]["content"]
        plan_id = generate_plan(provider, db, store, user_msg)
        state.plan_id = plan_id
        state.response = f"学习计划已创建！(Plan #{plan_id})\n\n输入 '进度' 查看计划详情。"
        return state

    def chat_node(state: AgentState) -> AgentState:
        # Load relevant memories for context
        context_messages = list(state.messages)

        # Find relevant topics from user message
        user_msg = state.messages[-1]["content"]
        topic = db.get_topic_by_name(user_msg.split()[0]) if user_msg.split() else None
        if topic:
            memories = db.get_memories_by_topic(topic.id)
            if memories:
                context = f"Previous knowledge:\n{memories[0].summary}\n{memories[0].key_points}"
                context_messages.insert(0, {"role": "system", "content": context})

        response = provider.chat(context_messages)
        state.response = response.content
        return state

    def memory_node(state: AgentState) -> AgentState:
        # Extract topic from conversation
        user_msg = state.messages[-1]["content"] if state.messages else ""
        words = user_msg.split()
        topic_name = words[0] if words else "general"

        consolidate_memory(provider, db, store, state.messages, topic_name)
        return state

    def query_node(state: AgentState) -> AgentState:
        state.response = build_progress_report(db)
        return state

    def recommender_node(state: AgentState) -> AgentState:
        state.response = generate_recommendations(provider, db, store)
        return state

    # Build graph
    graph = StateGraph(AgentState)
    graph.add_node("router", route)
    graph.add_node("planner", planner_node)
    graph.add_node("chat", chat_node)
    graph.add_node("memory", memory_node)
    graph.add_node("query", query_node)
    graph.add_node("recommender", recommender_node)

    graph.set_entry_point("router")

    graph.add_conditional_edges(
        "router",
        lambda s: s.intent,
        {
            "planner": "planner",
            "chat": "chat",
            "query": "query",
            "recommender": "recommender",
        },
    )

    graph.add_edge("planner", END)
    graph.add_edge("chat", "memory")
    graph.add_edge("memory", END)
    graph.add_edge("query", END)
    graph.add_edge("recommender", END)

    return graph.compile()
