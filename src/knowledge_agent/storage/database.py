import sqlite3
from datetime import datetime
from typing import List, Optional

from knowledge_agent.storage.models import (
    Memory,
    Plan,
    PlanStep,
    Progress,
    Topic,
    TopicRelation,
)


class Database:
    """SQLite database layer for the knowledge agent."""

    SCHEMA = """
    CREATE TABLE IF NOT EXISTS topics (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        domain TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'active',
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS topic_relations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        source_id INTEGER NOT NULL,
        target_id INTEGER NOT NULL,
        relation_type TEXT NOT NULL DEFAULT 'related',
        FOREIGN KEY (source_id) REFERENCES topics(id),
        FOREIGN KEY (target_id) REFERENCES topics(id)
    );

    CREATE TABLE IF NOT EXISTS plans (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        goal TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'active',
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS plan_steps (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        plan_id INTEGER NOT NULL,
        title TEXT NOT NULL,
        description TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'pending',
        "order" INTEGER NOT NULL DEFAULT 0,
        FOREIGN KEY (plan_id) REFERENCES plans(id)
    );

    CREATE TABLE IF NOT EXISTS memories (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        topic_id INTEGER NOT NULL,
        summary TEXT NOT NULL,
        key_points TEXT NOT NULL DEFAULT '',
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL,
        FOREIGN KEY (topic_id) REFERENCES topics(id)
    );

    CREATE TABLE IF NOT EXISTS progress (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        topic_id INTEGER NOT NULL,
        plan_id INTEGER NOT NULL,
        mastery_level REAL NOT NULL DEFAULT 0.0,
        last_reviewed TEXT NOT NULL,
        FOREIGN KEY (topic_id) REFERENCES topics(id),
        FOREIGN KEY (plan_id) REFERENCES plans(id)
    );
    """

    def __init__(self, db_path: str) -> None:
        self._conn = sqlite3.connect(db_path)
        self._conn.row_factory = sqlite3.Row
        self._conn.executescript(self.SCHEMA)

    def close(self) -> None:
        self._conn.close()

    # -- Topics --

    def insert_topic(self, topic: Topic) -> int:
        now = datetime.now().isoformat()
        cur = self._conn.execute(
            "INSERT INTO topics (name, domain, status, created_at, updated_at) VALUES (?, ?, ?, ?, ?)",
            (topic.name, topic.domain, topic.status, now, now),
        )
        self._conn.commit()
        return cur.lastrowid

    def get_topic(self, topic_id: int) -> Optional[Topic]:
        row = self._conn.execute(
            "SELECT * FROM topics WHERE id = ?", (topic_id,)
        ).fetchone()
        if row is None:
            return None
        return Topic(
            id=row["id"],
            name=row["name"],
            domain=row["domain"],
            status=row["status"],
            created_at=datetime.fromisoformat(row["created_at"]),
            updated_at=datetime.fromisoformat(row["updated_at"]),
        )

    def get_topic_by_name(self, name: str) -> Optional[Topic]:
        row = self._conn.execute(
            "SELECT * FROM topics WHERE name = ?", (name,)
        ).fetchone()
        if row is None:
            return None
        return Topic(
            id=row["id"],
            name=row["name"],
            domain=row["domain"],
            status=row["status"],
            created_at=datetime.fromisoformat(row["created_at"]),
            updated_at=datetime.fromisoformat(row["updated_at"]),
        )

    def list_topics(self, domain: Optional[str] = None) -> List[Topic]:
        if domain:
            rows = self._conn.execute(
                "SELECT * FROM topics WHERE domain = ? ORDER BY name", (domain,)
            ).fetchall()
        else:
            rows = self._conn.execute(
                "SELECT * FROM topics ORDER BY name"
            ).fetchall()
        return [
            Topic(
                id=r["id"],
                name=r["name"],
                domain=r["domain"],
                status=r["status"],
                created_at=datetime.fromisoformat(r["created_at"]),
                updated_at=datetime.fromisoformat(r["updated_at"]),
            )
            for r in rows
        ]

    # -- Topic Relations --

    def insert_relation(
        self, source_id: int, target_id: int, relation_type: str = "related"
    ) -> None:
        self._conn.execute(
            "INSERT INTO topic_relations (source_id, target_id, relation_type) VALUES (?, ?, ?)",
            (source_id, target_id, relation_type),
        )
        self._conn.commit()

    def get_relations(self, source_id: int) -> List[TopicRelation]:
        rows = self._conn.execute(
            "SELECT * FROM topic_relations WHERE source_id = ?", (source_id,)
        ).fetchall()
        return [
            TopicRelation(
                source_id=r["source_id"],
                target_id=r["target_id"],
                relation_type=r["relation_type"],
            )
            for r in rows
        ]

    # -- Plans --

    def insert_plan(self, plan: Plan) -> int:
        now = datetime.now().isoformat()
        cur = self._conn.execute(
            "INSERT INTO plans (goal, status, created_at, updated_at) VALUES (?, ?, ?, ?)",
            (plan.goal, plan.status, now, now),
        )
        self._conn.commit()
        return cur.lastrowid

    def get_plan(self, plan_id: int) -> Optional[Plan]:
        row = self._conn.execute(
            "SELECT * FROM plans WHERE id = ?", (plan_id,)
        ).fetchone()
        if row is None:
            return None
        return Plan(
            id=row["id"],
            goal=row["goal"],
            status=row["status"],
            created_at=datetime.fromisoformat(row["created_at"]),
            updated_at=datetime.fromisoformat(row["updated_at"]),
        )

    def list_plans(self) -> List[Plan]:
        rows = self._conn.execute("SELECT * FROM plans ORDER BY id").fetchall()
        return [
            Plan(
                id=r["id"],
                goal=r["goal"],
                status=r["status"],
                created_at=datetime.fromisoformat(r["created_at"]),
                updated_at=datetime.fromisoformat(r["updated_at"]),
            )
            for r in rows
        ]

    # -- Plan Steps --

    def insert_step(self, step: PlanStep) -> int:
        cur = self._conn.execute(
            'INSERT INTO plan_steps (plan_id, title, description, status, "order") VALUES (?, ?, ?, ?, ?)',
            (step.plan_id, step.title, step.description, step.status, step.order),
        )
        self._conn.commit()
        return cur.lastrowid

    def get_steps(self, plan_id: int) -> List[PlanStep]:
        rows = self._conn.execute(
            'SELECT * FROM plan_steps WHERE plan_id = ? ORDER BY "order"', (plan_id,)
        ).fetchall()
        return [
            PlanStep(
                id=r["id"],
                plan_id=r["plan_id"],
                title=r["title"],
                description=r["description"],
                status=r["status"],
                order=r["order"],
            )
            for r in rows
        ]

    def update_step_status(self, step_id: int, status: str) -> None:
        self._conn.execute(
            "UPDATE plan_steps SET status = ? WHERE id = ?", (status, step_id)
        )
        self._conn.commit()

    # -- Memories --

    def insert_memory(self, memory: Memory) -> int:
        now = datetime.now().isoformat()
        cur = self._conn.execute(
            "INSERT INTO memories (topic_id, summary, key_points, created_at, updated_at) VALUES (?, ?, ?, ?, ?)",
            (memory.topic_id, memory.summary, memory.key_points, now, now),
        )
        self._conn.commit()
        return cur.lastrowid

    def get_memories_by_topic(self, topic_id: int) -> List[Memory]:
        rows = self._conn.execute(
            "SELECT * FROM memories WHERE topic_id = ? ORDER BY created_at", (topic_id,)
        ).fetchall()
        return [
            Memory(
                id=r["id"],
                topic_id=r["topic_id"],
                summary=r["summary"],
                key_points=r["key_points"],
                created_at=datetime.fromisoformat(r["created_at"]),
                updated_at=datetime.fromisoformat(r["updated_at"]),
            )
            for r in rows
        ]

    def update_memory(
        self, memory_id: int, summary: Optional[str] = None, key_points: Optional[str] = None
    ) -> None:
        now = datetime.now().isoformat()
        parts = ["updated_at = ?"]
        params: list = [now]
        if summary is not None:
            parts.append("summary = ?")
            params.append(summary)
        if key_points is not None:
            parts.append("key_points = ?")
            params.append(key_points)
        params.append(memory_id)
        sql = f"UPDATE memories SET {', '.join(parts)} WHERE id = ?"
        self._conn.execute(sql, params)
        self._conn.commit()

    # -- Progress --

    def insert_progress(self, progress: Progress) -> int:
        now = datetime.now().isoformat()
        cur = self._conn.execute(
            "INSERT INTO progress (topic_id, plan_id, mastery_level, last_reviewed) VALUES (?, ?, ?, ?)",
            (progress.topic_id, progress.plan_id, progress.mastery_level, now),
        )
        self._conn.commit()
        return cur.lastrowid

    def get_progress_by_plan(self, plan_id: int) -> List[Progress]:
        rows = self._conn.execute(
            "SELECT * FROM progress WHERE plan_id = ?", (plan_id,)
        ).fetchall()
        return [
            Progress(
                id=r["id"],
                topic_id=r["topic_id"],
                plan_id=r["plan_id"],
                mastery_level=r["mastery_level"],
                last_reviewed=datetime.fromisoformat(r["last_reviewed"]),
            )
            for r in rows
        ]

    def update_progress(self, progress_id: int, mastery_level: float) -> None:
        now = datetime.now().isoformat()
        self._conn.execute(
            "UPDATE progress SET mastery_level = ?, last_reviewed = ? WHERE id = ?",
            (mastery_level, now, progress_id),
        )
        self._conn.commit()
