# Multi-Agent Code Sandbox

An autonomous **LangGraph** coding & verification system featuring **Planner**, **Coder**, and **Verifier** nodes, an optional **HumanApprovalGate**, **FastAPI SSE** streaming, a **React 19 + TypeScript** trace viewer, and isolated execution (`python:3.11-slim` Docker container with `network_mode="none"`, `256MB` RAM cap, and `10s` timeout, plus an isolated subprocess sandbox fallback).

---

## System Architecture

```mermaid
flowchart LR
    U[User Task] --> P[PlannerNode]
    P --> G{HumanApprovalGate}
    G -- Paused --> H[Awaiting Approval]
    G -- Approved --> C[CoderNode - Ollama / Fallback]
    C --> V[VerifierNode - Docker / Subprocess]
    V -- Exit 0 --> D[Passed + SSE Complete]
    V -- "Exit != 0 (<= 3 retries)" --> C
    V -- "Max Retries Exceeded" --> F[Failed]
```

---

## Quickstart

```bash
make setup
make test
make benchmark
make run
```

To start the React 19 live trace viewer:

```bash
cd frontend && npm install && npm run dev
```

---

## Benchmark Results (`benchmarks/eval_humaneval_subset.py`)

Evaluated locally on **10** algorithmic/data-processing tasks (`src/workflow.py` + `benchmarks/results.json`):

| Metric | Measured Result |
| :--- | :---: |
| **Tasks Evaluated** | 10 |
| **Pass@1** | 70.0% |
| **Pass@3 (with Self-Correction)** | 100.0% |
| **Average Retries** | 0.30 |
| **Average End-to-End Latency** | 28.16 ms |

---

## Project Structure

```text
├── .github/workflows/ci.yml
├── benchmarks/
│   ├── eval_humaneval_subset.py
│   └── results.json
├── docs/
│   └── architecture.md
├── frontend/                  # React 19 + TypeScript + Vite trace viewer
├── src/
│   ├── api.py                 # FastAPI + SSE streaming
│   ├── config.py
│   ├── docker_runner.py       # Docker SDK + subprocess sandbox
│   ├── schemas.py             # Pydantic models
│   └── workflow.py            # LangGraph state machine
├── tests/
│   ├── test_api.py
│   ├── test_docker_runner.py
│   └── test_workflow.py
├── Dockerfile
├── Makefile
├── docker-compose.yml
├── LICENSE
├── pyproject.toml
└── requirements.txt
```

---

Crafted by **Satyam Kumar** ([@Satyamjha108](https://github.com/Satyamjha108)) · Released under the MIT License.

---

## Visual Architecture & Reproducible Benchmarks

![Architecture Diagram](assets/architecture.svg)

![Benchmark Output](assets/demo_output.svg)

```bash
python scripts/benchmark.py   # regenerates benchmarks/results.json
```
