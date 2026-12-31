"""Check the local plan validator against valid and invalid task graphs."""

import subprocess
import sys
from pathlib import Path

import pytest


@pytest.mark.parametrize(
    ("tasks", "valid"),
    [
        ("[{id: build, depends_on: []}, {id: test, depends_on: [build]}]", True),
        ("[{id: a, depends_on: [missing]}]", False),
        ("[{id: a, depends_on: []}, {id: a, depends_on: []}]", False),
        ("[{id: a, depends_on: [b]}, {id: b, depends_on: [a]}]", False),
        ("[]", False),
        ("[{id: a, depends_on: bad}]", False),
    ],
)
def test_plan_graph(tmp_path: Path, tasks: str, valid: bool) -> None:
    plan = tmp_path / "PLANS.md"
    plan.write_text(f"```yaml\ntasks: {tasks}\n```\n", encoding="utf-8")
    script = Path(__file__).resolve().parents[1] / "scripts/check_plan.py"
    result = subprocess.run([sys.executable, str(script), str(plan)], capture_output=True)
    assert (result.returncode == 0) is valid, result.stderr
