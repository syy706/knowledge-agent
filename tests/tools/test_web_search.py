import pytest
from unittest.mock import patch, AsyncMock
from knowledge_agent.tools.web_search import web_search_tool, SearchResult


def test_search_result_dataclass():
    r = SearchResult(title="Test", url="https://example.com", snippet="A snippet.")
    assert r.title == "Test"


@pytest.mark.asyncio
async def test_web_search_returns_results():
    mock_response = {
        "results": [
            {"title": "Java 21", "url": "https://example.com", "content": "New features."}
        ]
    }
    with patch("httpx.AsyncClient.post", new_callable=AsyncMock) as mock_post:
        mock_post.return_value = AsyncMock(
            json=lambda: mock_response,
            raise_for_status=lambda: None,
        )
        results = await web_search_tool("Java 21 features", api_key="test-key")
        assert len(results) == 1
        assert results[0].title == "Java 21"
