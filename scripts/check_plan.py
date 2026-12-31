"""Validate task dependencies in each YAML plan in the project guide."""

import re
import sys
from graphlib import TopologicalSorter
from pathlib import Path

import yaml


def validate(text: str) -> None:
    plans = 0
    fences = re.compile(
        r"^ {0,3}(?P<fence>`{3,}|~{3,})[ \t]*ya?ml[ \t]*\n"
        r"(?P<body>.*?)^ {0,3}(?P=fence)(?P<extra>[`~]*)[ \t]*$",
        re.M | re.S | re.I,
    )
    for match in fences.finditer(text):
        if match["extra"].strip(match["fence"][0]):
            raise ValueError("Mixed closing fence")
        block = match["body"]
        data = yaml.safe_load(block)
        if not isinstance(data, dict) or "tasks" not in data:
            continue
        graph: dict[str, list[str]] = {}
        for task in data["tasks"]:
            name, deps = task["id"], task["depends_on"]
            if not isinstance(name, str) or not name.strip() or name in graph:
                raise ValueError(f"Invalid or duplicate task ID: {name!r}")
            if not isinstance(deps, list) or not all(isinstance(d, str) for d in deps):
                raise ValueError(f"Invalid dependencies for {name}")
            graph[name] = deps
        missing = {dep for deps in graph.values() for dep in deps} - graph.keys()
        if not graph or missing:
            raise ValueError(f"Empty plan or unknown dependencies: {sorted(missing)}")
        TopologicalSorter(graph).prepare()
        plans += 1
    if not plans:
        raise ValueError("No YAML task graph found")


if __name__ == "__main__":
    validate(Path(sys.argv[1]).read_text(encoding="utf-8"))
