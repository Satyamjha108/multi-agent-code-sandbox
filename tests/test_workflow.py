from src.docker_runner import DockerSandboxRunner
from src.schemas import CodeArtifact, TaskPlan
from src.workflow import MultiAgentSandboxWorkflow


def test_self_correction_loop_recovers_on_second_attempt() -> None:
    def flaky_coder(task: str, plan: TaskPlan, prev_err: str | None, attempt: int) -> CodeArtifact:
        if attempt == 1:
            return CodeArtifact(code="assert 1 == 2\n")
        assert prev_err is not None
        return CodeArtifact(code="assert 2 + 2 == 4\nprint('fixed')\n")

    wf = MultiAgentSandboxWorkflow(
        runner=DockerSandboxRunner(prefer_docker=False),
        max_retries=3,
        code_generator=flaky_coder,
    )
    res = wf.run("Verify addition")
    assert res.status == "passed"
    assert res.attempts == 2
    assert res.execution is not None
    assert "fixed" in res.execution.stdout


def test_human_approval_gate_pauses_execution() -> None:
    wf = MultiAgentSandboxWorkflow(runner=DockerSandboxRunner(prefer_docker=False))
    res = wf.run("Write file", require_approval=True, approved=False)
    assert res.status == "awaiting_approval"
    assert res.attempts == 0
    assert res.execution is None
