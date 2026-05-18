import os
from pathlib import Path

# Config values loaded from environment
# load_dotenv() should be called in main.py before importing this module
PROTOCOL = os.getenv("PROTOCOL", "openai")
METHOD = os.getenv("METHOD", "sdk")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
OPENAI_BASE_URL = os.getenv("OPENAI_BASE_URL", "")
ANTHROPIC_BASE_URL = os.getenv("ANTHROPIC_BASE_URL", "")
MODEL_ID = os.getenv("MODEL_ID", "")
KNOWLEDGE_BASE_PATH = os.getenv("KNOWLEDGE_BASE_PATH", str(Path.home() / "knowledge-base"))
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY", "")
