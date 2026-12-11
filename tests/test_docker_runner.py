from src.docker_runner import DockerSandboxRunner


def test_runner_executes_valid_script() -> None:
    runner = DockerSandboxRunner(prefer_docker=False, timeout_sec=5.0)
    res = runner.run("print(sum([1, 2, 3, 4]))\n")
    assert res.exit_code == 0
    assert res.stdout.strip() == "10"
    assert res.execution_time_ms >= 0.0


def test_runner_captures_runtime_error() -> None:
    runner = DockerSandboxRunner(prefer_docker=False, timeout_sec=5.0)
    res = runner.run("raise ValueError('boom')\n")
    assert res.exit_code != 0
    assert "ValueError: boom" in res.stderr


def test_runner_enforces_timeout() -> None:
    runner = DockerSandboxRunner(prefer_docker=False, timeout_sec=0.3)
    res = runner.run("import time\ntime.sleep(2.0)\n")
    assert res.exit_code == 124
    assert "timed out" in res.stderr.lower()
