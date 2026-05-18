from knowledge_agent.config import (
    ANTHROPIC_API_KEY,
    ANTHROPIC_BASE_URL,
    METHOD,
    MODEL_ID,
    OPENAI_BASE_URL,
    PROTOCOL,
)
from knowledge_agent.llm.base import LLMProvider


def create_provider() -> LLMProvider:
    if not ANTHROPIC_API_KEY:
        raise ValueError(
            "API key required. Set ANTHROPIC_API_KEY in .env or environment"
        )

    protocol = PROTOCOL.lower()
    method = METHOD.lower()
    model = MODEL_ID or "gpt-4o"

    if protocol == "openai":
        from knowledge_agent.llm.openai_provider import OpenAICurlProvider, OpenAISDKProvider

        base_url = OPENAI_BASE_URL or None
        if method == "curl":
            return OpenAICurlProvider(api_key=ANTHROPIC_API_KEY, model=model, base_url=base_url)
        return OpenAISDKProvider(api_key=ANTHROPIC_API_KEY, model=model, base_url=base_url)

    elif protocol == "anthropic":
        from knowledge_agent.llm.anthropic_provider import AnthropicCurlProvider, AnthropicSDKProvider

        base_url = ANTHROPIC_BASE_URL or None
        if method == "curl":
            return AnthropicCurlProvider(api_key=ANTHROPIC_API_KEY, model=model, base_url=base_url)
        return AnthropicSDKProvider(api_key=ANTHROPIC_API_KEY, model=model, base_url=base_url)

    else:
        raise ValueError(f"Unknown protocol: {PROTOCOL}. Use 'openai' or 'anthropic'.")
