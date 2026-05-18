from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class Topic:
    id: Optional[int]
    name: str
    domain: str
    status: str = "active"
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)


@dataclass
class TopicRelation:
    source_id: int
    target_id: int
    relation_type: str = "related"


@dataclass
class Plan:
    id: Optional[int]
    goal: str
    status: str = "active"
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)


@dataclass
class PlanStep:
    id: Optional[int]
    plan_id: int
    title: str
    description: str
    status: str = "pending"
    order: int = 0


@dataclass
class Memory:
    id: Optional[int]
    topic_id: int
    summary: str
    key_points: str = ""
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)


@dataclass
class Progress:
    id: Optional[int]
    topic_id: int
    plan_id: int
    mastery_level: float = 0.0
    last_reviewed: datetime = field(default_factory=datetime.now)
