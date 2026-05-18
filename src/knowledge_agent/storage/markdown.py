import re
from pathlib import Path
from typing import Optional


class MarkdownStore:
    def __init__(self, base_path: str):
        self.base_path = Path(base_path)
        for subdir in ["plans", "topics", "memories", "recommendations"]:
            (self.base_path / subdir).mkdir(parents=True, exist_ok=True)

    # --- Plans ---
    def write_plan(self, name: str, content: str):
        path = self.base_path / "plans" / f"{name}.md"
        path.write_text(content, encoding="utf-8")

    def read_plan(self, name: str) -> str:
        path = self.base_path / "plans" / f"{name}.md"
        return path.read_text(encoding="utf-8")

    def list_plans(self) -> list[str]:
        return [p.stem for p in (self.base_path / "plans").glob("*.md")]

    # --- Topics ---
    def write_topic(self, domain: str, name: str, content: str):
        topic_dir = self.base_path / "topics" / domain
        topic_dir.mkdir(parents=True, exist_ok=True)
        path = topic_dir / f"{name}.md"
        path.write_text(content, encoding="utf-8")

    def read_topic(self, domain: str, name: str) -> str:
        path = self.base_path / "topics" / domain / f"{name}.md"
        return path.read_text(encoding="utf-8")

    def list_topics(self, domain: Optional[str] = None) -> list[str]:
        if domain:
            topic_dir = self.base_path / "topics" / domain
            if not topic_dir.exists():
                return []
            return [p.stem for p in topic_dir.glob("*.md")]
        topics = []
        for domain_dir in (self.base_path / "topics").iterdir():
            if domain_dir.is_dir():
                for p in domain_dir.glob("*.md"):
                    topics.append(p.stem)
        return topics

    # --- Memories ---
    def write_memory(self, name: str, content: str):
        path = self.base_path / "memories" / f"{name}.md"
        path.write_text(content, encoding="utf-8")

    def read_memory(self, name: str) -> str:
        path = self.base_path / "memories" / f"{name}.md"
        return path.read_text(encoding="utf-8")

    def list_memories(self) -> list[str]:
        return [p.stem for p in (self.base_path / "memories").glob("*.md")]

    # --- Recommendations ---
    def write_recommendation(self, name: str, content: str):
        path = self.base_path / "recommendations" / f"{name}.md"
        path.write_text(content, encoding="utf-8")

    def read_recommendation(self, name: str) -> str:
        path = self.base_path / "recommendations" / f"{name}.md"
        return path.read_text(encoding="utf-8")

    # --- Utilities ---
    @staticmethod
    def extract_wikilinks(content: str) -> list[str]:
        return re.findall(r"\[\[([^\]]+)\]\]", content)
