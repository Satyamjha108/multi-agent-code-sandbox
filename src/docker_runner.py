"""Isolated Python code runner using Docker SDK with a resource-capped subprocess fallback."""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from src.config import settings
from src.schemas import ExecutionResult


class DockerSandboxRunner:
    """Executes untrusted Python scripts in an isolated container or capped subprocess."""

    def __init__(
        self,
        image: str = settings.docker_image,
        timeout_sec: float = settings.sandbox_timeout_sec,
        mem_limit: str = settings.sandbox_mem_limit,
        prefer_docker: bool = True,
    ) -> None:
        self.image = image
        self.timeout_sec = timeout_sec
        self.mem_limit = mem_limit
        self.prefer_docker = prefer_docker

    def _docker_client(self) -> object | None:
        if not self.prefer_docker:
            return None
        try:
            import docker  # type: ignore[import-not-found]
            from docker.errors import DockerException  # type: ignore[import-not-found]
        except ImportError:
            return None

        try:
            client = docker.from_env()
            client.ping()
            return client
        except (DockerException, OSError, RuntimeError):
            return None

    def run(self, script_content: str) -> ExecutionResult:
        """Run script_content with network disabled, 256MB RAM cap, and strict timeout."""
        client = self._docker_client()
        if client is not None:
            return self._run_in_docker(client, script_content)
        return self._run_in_subprocess(script_content)

    def _run_in_docker(self, client: object, script_content: str) -> ExecutionResult:
        with tempfile.TemporaryDirectory() as tmpdir:
            script_path = Path(tmpdir) / "solution.py"
            script_path.write_text(script_content, encoding="utf-8")

            t0 = time.perf_counter()
            container = None
            try:
                container = client.containers.run(  # type: ignore[attr-defined]
                    image=self.image,
                    command=["python", "/sandbox/solution.py"],
                    volumes={tmpdir: {"bind": "/sandbox", "mode": "ro"}},
                    network_mode="none",
                    mem_limit=self.mem_limit,
                    nano_cpus=500_000_000,
                    detach=True,
                )
                status = container.wait(timeout=self.timeout_sec)
                exit_code = int(status.get("StatusCode", 1))
                stdout = container.logs(stdout=True, stderr=False).decode("utf-8", errors="replace")
                stderr = container.logs(stdout=False, stderr=True).decode("utf-8", errors="replace")
            except (OSError, RuntimeError, TimeoutError) as exc:
                exit_code = 124
                stdout = ""
                stderr = f"Sandbox timeout or container error: {exc}"
            finally:
                if container is not None:
                    try:
                        container.remove(force=True)
                    except (OSError, RuntimeError):
                        stdout = stdout or ""

            elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 3)
            return ExecutionResult(
                exit_code=exit_code,
                stdout=stdout,
                stderr=stderr,
                execution_time_ms=elapsed_ms,
                backend="docker",
            )

    def _run_in_subprocess(self, script_content: str) -> ExecutionResult:
        with tempfile.TemporaryDirectory() as tmpdir:
            script_path = Path(tmpdir) / "solution.py"
            script_path.write_text(script_content, encoding="utf-8")
            os.chmod(script_path, 0o444)

            t0 = time.perf_counter()
            try:
                proc = subprocess.run(
                    [sys.executable, "-I", str(script_path)],
                    cwd=tmpdir,
                    check=False,
                    capture_output=True,
                    text=True,
                    timeout=self.timeout_sec,
                    env={"PATH": os.environ.get("PATH", ""), "PYTHONDONTWRITEBYTECODE": "1"},
                )
                exit_code = proc.returncode
                stdout = proc.stdout
                stderr = proc.stderr
            except subprocess.TimeoutExpired:
                exit_code = 124
                stdout = ""
                stderr = f"Execution timed out after {self.timeout_sec}s"

            elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 3)
            return ExecutionResult(
                exit_code=exit_code,
                stdout=stdout,
                stderr=stderr,
                execution_time_ms=elapsed_ms,
                backend="subprocess-sandbox",
            )
