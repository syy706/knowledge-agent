import os
from pathlib import Path


def test_config_loads_from_env(monkeypatch):
    monkeypatch.setenv("PROTOCOL", "anthropic")
    monkeypatch.setenv("METHOD", "curl")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")
    monkeypatch.setenv("ANTHROPIC_BASE_URL", "https://proxy.com/anthropic")
    monkeypatch.setenv("MODEL_ID", "mimo-v2.5-pro")

    # Re-import to pick up new env vars
    import importlib
    import knowledge_agent.config as config_mod
    importlib.reload(config_mod)

    assert config_mod.PROTOCOL == "anthropic"
    assert config_mod.METHOD == "curl"
    assert config_mod.ANTHROPIC_API_KEY == "test-key"
    assert config_mod.ANTHROPIC_BASE_URL == "https://proxy.com/anthropic"
    assert config_mod.MODEL_ID == "mimo-v2.5-pro"


def test_config_defaults(monkeypatch):
    monkeypatch.delenv("PROTOCOL", raising=False)
    monkeypatch.delenv("METHOD", raising=False)
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.delenv("MODEL_ID", raising=False)

    import importlib
    import knowledge_agent.config as config_mod
    importlib.reload(config_mod)

    assert config_mod.PROTOCOL == "openai"
    assert config_mod.METHOD == "sdk"
    assert config_mod.ANTHROPIC_API_KEY == ""
    assert config_mod.KNOWLEDGE_BASE_PATH.endswith("knowledge-base")
