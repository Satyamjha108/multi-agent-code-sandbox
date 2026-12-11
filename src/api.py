"""FastAPI backend with Server-Sent Events (SSE) agent trace streaming."""

from __future__ import annotations

import json
from collections.abc import Iterator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from src.schemas import SandboxRunResponse
from src.workflow import MultiAgentSandboxWorkflow

app = FastAPI(
    title="Multi-Agent Code Sandbox",
    version="0.1.0",
    description="LangGraph Planner/Coder/Verifier with isolated Docker/subprocess execution.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

_workflow = MultiAgentSandboxWorkflow()


class RunRequest(BaseModel):
    task: str = Field(..., min_length=3)
    require_approval: bool = False
    approved: bool = True


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/run", response_model=SandboxRunResponse)
def run_task(payload: RunRequest) -> SandboxRunResponse:
    return _workflow.run(
        task=payload.task,
        require_approval=payload.require_approval,
        approved=payload.approved,
    )


@app.post("/stream")
def stream_task(payload: RunRequest) -> StreamingResponse:
    result = _workflow.run(
        task=payload.task,
        require_approval=payload.require_approval,
        approved=payload.approved,
    )

    def event_stream() -> Iterator[str]:
        for ev in result.trace:
            yield f"data: {json.dumps(ev.model_dump())}\n\n"
        yield f"event: complete\ndata: {json.dumps(result.model_dump())}\n\n"

    return StreamingResponse(event_stream(), media_type="text/event-stream")
