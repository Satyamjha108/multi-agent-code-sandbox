"""Pydantic structured schemas for agent planning, code generation, and sandbox results."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class PlanStep(BaseModel):
    step_id: int
    title: str
    description: str


class TaskPlan(BaseModel):
    task: str
    steps: list[PlanStep] = Field(default_factory=list)
    requires_approval: bool = False


class CodeArtifact(BaseModel):
    code: str
    entry_assertions: list[str] = Field(default_factory=list)
    rationale: str = ""


class ExecutionResult(BaseModel):
    exit_code: int
    stdout: str
    stderr: str
    execution_time_ms: float
    backend: Literal["docker", "subprocess-sandbox"]


class TraceEvent(BaseModel):
    node: str
    status: str
    detail: str
    attempt: int = 0


class SandboxRunResponse(BaseModel):
    task: str
    status: Literal["passed", "failed", "awaiting_approval"]
    attempts: int
    plan: TaskPlan
    code: str
    execution: ExecutionResult | None = None
    trace: list[TraceEvent] = Field(default_factory=list)
