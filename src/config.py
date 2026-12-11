"""Runtime configuration for the Multi-Agent Code Sandbox."""

from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    ollama_base_url: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    ollama_model: str = os.getenv("OLLAMA_MODEL", "qwen2.5-coder:1.5b-base")
    sandbox_timeout_sec: float = float(os.getenv("SANDBOX_TIMEOUT_SEC", "10.0"))
    sandbox_mem_limit: str = os.getenv("SANDBOX_MEM_LIMIT", "256m")
    max_retries: int = int(os.getenv("MAX_RETRIES", "3"))
    docker_image: str = os.getenv("DOCKER_IMAGE", "python:3.11-slim")


settings = Settings()
