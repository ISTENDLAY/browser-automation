"""Data models for task execution tracking (TaskExecution, StepRecord)."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


class TaskStatus(str, Enum):
    PLANNING = "planning"
    EXECUTING = "executing"
    WAITING_CONFIRMATION = "waiting_confirmation"
    WAITING_HUMAN = "waiting_human"
    COMPLETED = "completed"
    FAILED = "failed"


class StepStatus(str, Enum):
    SUCCESS = "success"
    FAILED = "failed"
    RETRIED = "retried"
    SKIPPED = "skipped"


@dataclass
class StepRecord:
    step_number: int
    description: str
    actions: list[str] = field(default_factory=list)
    duration: float = 0.0
    status: StepStatus = StepStatus.SUCCESS
    error: str | None = None


@dataclass
class TaskExecution:
    task: str
    status: TaskStatus = TaskStatus.PLANNING
    steps: list[StepRecord] = field(default_factory=list)
    started_at: datetime = field(default_factory=datetime.now)
    completed_at: datetime | None = None

    @property
    def total_duration(self) -> float:
        end = self.completed_at or datetime.now()
        return (end - self.started_at).total_seconds()

    def complete(self) -> None:
        self.status = TaskStatus.COMPLETED
        self.completed_at = datetime.now()

    def fail(self) -> None:
        self.status = TaskStatus.FAILED
        self.completed_at = datetime.now()
