"""Validate task dependencies in each YAML plan in the project guide."""

import re
import sys
from graphlib import TopologicalSorter
from pathlib import Path

import yaml


class UniqueLoader(yaml.SafeLoader):
    """Reject ambiguous plan mappings before they overwrite an earlier value."""

    def compose_mapping_node(self, anchor):
        # Inspect explicit keys before SafeLoader expands inherited defaults.
        node = super().compose_mapping_node(anchor)
        keys = set()
        merge_key = object()
        for key, _ in node.value:
            if not isinstance(key, yaml.ScalarNode):
                raise TypeError("Plan keys must be scalars")
            if key.tag == "tag:yaml.org,2002:merge":
                identity = merge_key
            elif key.tag == "tag:yaml.org,2002:value":
                identity = key.value  # SafeLoader converts this tag to str.
            else:
                identity = self.construct_object(key)
            if identity in keys:
                raise ValueError("Duplicate YAML mapping key")
            keys.add(identity)
        return node


def plan_blocks(text: str):
    marker = ""
    language = ""
    block = []
    contract = False
    required = False
    for line in text.splitlines():
        if marker:
            closing = line.rstrip(" \t").lstrip(" ")
            if (
                not line.startswith("    ")
                and len(closing) >= len(marker)
                and set(closing) == {marker[0]}
            ):
                if language in {"yaml", "yml"}:
                    yield "\n".join(block), contract
                    required = False
                marker = ""
            else:
                block.append(line)
            continue
        opening = re.fullmatch(r" {0,3}(`{3,}|~{3,})(.*)", line)
        if opening:
            marker, info = opening.groups()
            language = info.strip().lower()
            block = []
        elif re.match(r"^ {0,3}#{1,2}(?:[ \t]|$)", line):
            if required:
                raise ValueError("Missing YAML graph in Task Graph Contract")
            contract = (
                line.strip().rstrip("#").rstrip().casefold() == "## task graph contract"
            )
            required = contract
    if marker or required:
        raise ValueError("Unclosed fence or missing Task Graph Contract graph")


def validate(text: str) -> None:
    plans = 0
    for block, contract in plan_blocks(text):
        data = yaml.load(block, Loader=UniqueLoader)
        if not isinstance(data, dict) or "tasks" not in data:
            if contract:
                raise ValueError("Missing tasks in Task Graph Contract")
            continue
        if not isinstance(data["tasks"], list):
            raise TypeError("Expected a task list")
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
