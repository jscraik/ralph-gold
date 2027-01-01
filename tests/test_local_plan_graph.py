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
    result = subprocess.run(
        [sys.executable, str(script), str(plan)], capture_output=True, check=False
    )
    assert (result.returncode == 0) is valid, result.stderr


@pytest.mark.parametrize("fence", ["  ```", "````", "~~~"])
def test_invalid_second_plan(tmp_path: Path, fence: str) -> None:
    plan = tmp_path / "PLANS.md"
    plan.write_text(
        "```yaml\ntasks: [{id: a, depends_on: []}]\n```\n"
        f"{fence}yaml\ntasks: [{{id: b, depends_on: [missing]}}]\n{fence}\n",
        encoding="utf-8",
    )
    script = Path(__file__).resolve().parents[1] / "scripts/check_plan.py"
    result = subprocess.run(
        [sys.executable, str(script), str(plan)], capture_output=True, check=False
    )
    assert result.returncode and b"unknown dependencies" in result.stderr


@pytest.mark.parametrize("marker,other", [("`", "~"), ("~", "`")])
def test_mixed_markers_are_yaml_content(
    tmp_path: Path, marker: str, other: str
) -> None:
    plan = tmp_path / "PLANS.md"
    plan.write_text(
        f"{marker * 3}yaml\nnotes: |\n  {marker * 3}{other}\n"
        f"tasks: [{{id: build, depends_on: []}}]\n{marker * 4}\n",
        encoding="utf-8",
    )
    script = Path(__file__).resolve().parents[1] / "scripts/check_plan.py"
    subprocess.run([sys.executable, str(script), str(plan)], check=True)


@pytest.mark.parametrize(
    ("prefix", "valid"),
    [
        (
            "\x60\x60\x60\x60text\n\x60\x60\x60yaml\ntasks: []\n\x60\x60\x60\n\x60\x60\x60\x60",
            True,
        ),
        (
            "~~~yaml\ntasks: [{id: a, depends_on: [missing], depends_on: []}]\n~~~",
            False,
        ),
        ("~~~yaml\ntasks: []\ntasks: [{id: a, depends_on: []}]\n~~~", False),
        ("## Task Graph Contract\n~~~yaml\ntask: []\n~~~", False),
        ("## Task Graph Contract", False),
        (
            "~~~yaml\ntasks: [{id: a, depends_on: [missing], !!value depends_on: []}]\n~~~",
            False,
        ),
        ("~~~yaml\ntasks: []\n!!value tasks: [{id: a, depends_on: []}]\n~~~", False),
        ("~~~yaml\nmetadata: {true: a, yes: b}\n~~~", False),
        ("~~~yaml\nmetadata: {11: a, 0xB: b}\n~~~", False),
        ("~~~yaml\nmetadata: {'11': a, 11: b}\n~~~", True),
        (
            "~~~yaml\ndefaults: &d {id: base, depends_on: []}\ntasks: [{<<: *d, id: build}]\n~~~",
            True,
        ),
        (
            "~~~yaml\ndefaults: &d {id: base, depends_on: [missing]}\ntasks: [{<<: *d, id: build, depends_on: []}]\n~~~",
            True,
        ),
        (
            "~~~yaml\ndefaults: &d {id: base, id: other, depends_on: []}\ntasks: [{<<: *d}]\n~~~",
            False,
        ),
        (
            "~~~yaml\ndefaults: &d {id: base, depends_on: []}\ntasks: [{<<: *d, id: a, id: b}]\n~~~",
            False,
        ),
        ("## Task Graph Contract\n~~~yml\ntasks: [{id: a, depends_on: []}]\n~~~", True),
    ],
)
def test_contract_before_example(tmp_path: Path, prefix: str, valid: bool) -> None:
    plan = tmp_path / "PLANS.md"
    plan.write_text(
        prefix + "\n## Example\n~~~yaml\ntasks: [{id: b, depends_on: []}]\n~~~\n",
        encoding="utf-8",
    )
    script = Path(__file__).resolve().parents[1] / "scripts/check_plan.py"
    result = subprocess.run(
        [sys.executable, str(script), str(plan)], capture_output=True, check=False
    )
    assert (result.returncode == 0) is valid, result.stderr
