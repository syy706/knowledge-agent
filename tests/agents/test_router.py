import pytest
from unittest.mock import MagicMock
from knowledge_agent.agents.router import classify_intent
from knowledge_agent.llm.base import LLMResponse


def test_classify_intent_planner():
    mock_provider = MagicMock()
    mock_provider.chat.return_value = LLMResponse(content="planner")
    intent = classify_intent(mock_provider, "我想学 Java")
    assert intent == "planner"


def test_classify_intent_query():
    mock_provider = MagicMock()
    mock_provider.chat.return_value = LLMResponse(content="query")
    intent = classify_intent(mock_provider, "我学到哪了？")
    assert intent == "query"


def test_classify_intent_recommender():
    mock_provider = MagicMock()
    mock_provider.chat.return_value = LLMResponse(content="recommender")
    intent = classify_intent(mock_provider, "推荐我下一步学什么")
    assert intent == "recommender"


def test_classify_intent_chat():
    mock_provider = MagicMock()
    mock_provider.chat.return_value = LLMResponse(content="chat")
    intent = classify_intent(mock_provider, "Java 的 GC 机制是什么？")
    assert intent == "chat"
