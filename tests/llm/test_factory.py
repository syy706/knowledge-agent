import pytest
import importlib
from knowledge_agent.llm.base import LLMProvider


def _reload_config(monkeypatch, **env_vars):
    """Set env vars and reload config module."""
    for key, value in env_vars.items():
        monkeypatch.setenv(key, value)
    import knowledge_agent.config as config_mod
    importlib.reload(config_mod)
    import knowledge_agent.llm.factory as factory_mod
    importlib.reload(factory_mod)
    return factory_mod


def test_create_provider_raises_without_api_key(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    factory_mod = _reload_config(monkeypatch, ANTHROPIC_API_KEY="")
    with pytest.raises(ValueError, match="API key required"):
        factory_mod.create_provider()


def test_create_provider_openai_sdk(monkeypatch):
    factory_mod = _reload_config(
        monkeypatch,
        ANTHROPIC_API_KEY="test-key",
        PROTOCOL="openai",
        METHOD="sdk",
        MODEL_ID="gpt-4o",
    )
    provider = factory_mod.create_provider()
    assert isinstance(provider, LLMProvider)


def test_create_provider_openai_curl(monkeypatch):
    factory_mod = _reload_config(
        monkeypatch,
        ANTHROPIC_API_KEY="test-key",
        PROTOCOL="openai",
        METHOD="curl",
        MODEL_ID="gpt-4o",
    )
    provider = factory_mod.create_provider()
    assert isinstance(provider, LLMProvider)


def test_create_provider_anthropic_sdk(monkeypatch):
    factory_mod = _reload_config(
        monkeypatch,
        ANTHROPIC_API_KEY="test-key",
        PROTOCOL="anthropic",
        METHOD="sdk",
        MODEL_ID="claude-sonnet-4-20250514",
    )
    provider = factory_mod.create_provider()
    assert isinstance(provider, LLMProvider)


def test_create_provider_anthropic_curl(monkeypatch):
    factory_mod = _reload_config(
        monkeypatch,
        ANTHROPIC_API_KEY="test-key",
        PROTOCOL="anthropic",
        METHOD="curl",
        MODEL_ID="claude-sonnet-4-20250514",
    )
    provider = factory_mod.create_provider()
    assert isinstance(provider, LLMProvider)


def test_create_provider_unknown_protocol(monkeypatch):
    factory_mod = _reload_config(
        monkeypatch,
        ANTHROPIC_API_KEY="test-key",
        PROTOCOL="unknown",
        METHOD="sdk",
    )
    with pytest.raises(ValueError, match="Unknown protocol"):
        factory_mod.create_provider()


def test_create_provider_with_base_url(monkeypatch):
    factory_mod = _reload_config(
        monkeypatch,
        ANTHROPIC_API_KEY="test-key",
        PROTOCOL="openai",
        METHOD="sdk",
        OPENAI_BASE_URL="https://proxy.com/v1",
        MODEL_ID="mimo-v2.5-pro",
    )
    provider = factory_mod.create_provider()
    assert isinstance(provider, LLMProvider)
