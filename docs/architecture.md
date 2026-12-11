# Multi-Agent Code Sandbox Architecture

1. **PlannerNode:** Decomposes the user's coding request into structured `PlanStep` items.
2. **HumanApprovalGate:** Optional pause gate when `require_approval=true` before code execution.
3. **CoderNode:** Synthesizes self-contained Python code + assertions using local Ollama (`qwen2.5-coder:1.5b-base` / `7b`) or deterministic fallback.
4. **VerifierNode:** Executes the script via `DockerSandboxRunner` (`python:3.11-slim`, `network_mode="none"`, `mem_limit="256m"`, 10s timeout) with an isolated subprocess fallback when Docker daemon is unavailable.
5. **Self-Correction Loop:** Non-zero exit codes route `stderr` back to `CoderNode` up to `max_retries=3`.
