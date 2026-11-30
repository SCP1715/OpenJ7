#!/usr/bin/env python3
"""Split the four remaining wide CHM diagrams at named algorithm steps."""

from __future__ import annotations

import json
import re
import textwrap
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
CHM = ROOT / "docs" / "chm"
SOURCE = CHM / "clean-mmd-split-cohort-20261106-final"
OUTPUT = CHM / "clean-mmd-final-parts-20261106"

SPLITS: dict[str, list[list[int]]] = {
    "SPEC-diagnostics-025": [[4], [7]],
    "SPEC-diagnostics-041": [[4], [8], []],
    "SPEC-final-A817": [[], [], [7]],
    "SPEC-reset-and-startup-102": [[2], []],
}

NODE_GROUPS: dict[str, dict[int, dict[str, int]]] = {
    "SPEC-final-A817": {
        2: {
            "START": 0,
            "IN_P1_4_1": 0,
            "M4_1": 0,
            "M4_2": 0,
            "D4_1": 1,
            "A5_1": 1,
            "T5_2": 1,
        }
    }
}

EDGE = re.compile(r"^\s*([A-Z][A-Z0-9_]*)\s*-->\s*(?:\|([^|]*)\|\s*)?([A-Z][A-Z0-9_]*)\s*$")
DECLARATION = re.compile(r"^\s*([A-Z][A-Z0-9_]*)\s*(?=[\[({])")
STEP = re.compile(r"^[A-Z](\d+)_")
DESTINATION_STEP = re.compile(r"_S(\d+)(?:_|$)")


def read_graph(path: Path) -> tuple[list[str], list[str], dict[str, str], list[tuple[str, str, str | None]]]:
    lines = path.read_text(encoding="utf-8").splitlines()
    header: list[str] = []
    assignments: list[str] = []
    declarations: dict[str, str] = {}
    edges: list[tuple[str, str, str | None]] = []
    for line in lines:
        match = EDGE.match(line)
        if match:
            edges.append((match.group(1), match.group(3), match.group(2)))
            continue
        declaration = DECLARATION.match(line)
        if declaration:
            declarations[declaration.group(1)] = line.strip()
            continue
        if line.strip().startswith("class "):
            assignments.append(line.strip())
            continue
        header.append(line)
    return header, assignments, declarations, edges


def step_for(node: str) -> int | None:
    match = STEP.match(node)
    if match:
        return int(match.group(1))
    match = DESTINATION_STEP.search(node)
    return int(match.group(1)) if match else None


def chunk_for_step(step: int | None, thresholds: list[int]) -> int:
    if step is None:
        return 0
    return sum(step > threshold for threshold in thresholds)


def wrap_mermaid_node(line: str) -> str:
    match = re.search(r'(["\'])(.*?)(\1)', line)
    if not match:
        return line
    label = match.group(2)
    fragments = []
    for fragment in label.split("<br/>"):
        fragments.append("<br/>".join(textwrap.wrap(
            fragment, width=5, break_long_words=False, break_on_hyphens=False
        )) or fragment)
    wrapped = "<br/>".join(fragments)
    return line[:match.start(2)] + wrapped + line[match.end(2):]


def render_split(
    header: list[str], assignments: list[str], declarations: dict[str, str],
    edges: list[tuple[str, str, str | None]], thresholds: list[int],
    node_groups: dict[str, int] | None = None,
) -> list[str]:
    node_groups = node_groups or {}
    chunks = max(
        len(thresholds) + 1,
        max(node_groups.values(), default=0) + 1,
    )
    external_outputs = {node for node in declarations if node.startswith(("NEXT_", "RETURN_"))}
    groups = {node: chunk_for_step(step_for(node), thresholds) for node in declarations}
    groups.update(node_groups)
    for node in declarations:
        if node == "START":
            groups[node] = 0
        elif node == "END":
            groups[node] = chunks - 1
        elif node.startswith("IN_"):
            targets = [target for source, target, _ in edges if source == node]
            groups[node] = min((groups.get(target, 0) for target in targets), default=0)

    boundary_edges: list[tuple[int, int, int, str, str, str | None]] = []
    for edge_index, (source, target, label) in enumerate(edges, 1):
        left = groups.get(source, 0)
        right = groups.get(target, left)
        if source == "START" and target.startswith("IN_"):
            continue
        if target in external_outputs:
            continue
        if left != right:
            boundary_edges.append((edge_index, left, right, source, target, label))

    graphs: list[str] = []
    for chunk in range(chunks):
        output = ["flowchart LR"]
        output.extend(line for line in header if line.strip().startswith("classDef "))
        output.append(f"%% Logical segment {chunk + 1}/{chunks}; flow remains left to right.")
        local_nodes = [
            node for node in declarations
            if node in groups and groups[node] == chunk and node not in external_outputs
        ]
        for edge_index, (source, target, label) in enumerate(edges, 1):
            if target in external_outputs and groups.get(source, 0) == chunk:
                ident = f"ORIGINAL_OUT_{edge_index}"
                next_step = step_for(target)
                if target.startswith("RETURN_"):
                    text = "Вернуть управление вызывающей функции"
                elif next_step is not None:
                    text = f"К следующему фрагменту: шаг {next_step}"
                else:
                    text = "Продолжить алгоритм в следующей части"
                declarations[ident] = f'{ident}["{text}"]'
                local_nodes.append(ident)
        for edge_index, source_chunk, target_chunk, _, target, _ in boundary_edges:
            if source_chunk == chunk:
                ident = f"CONT_OUT_{edge_index}"
                declarations[ident] = f'{ident}["Продолжить в части {target_chunk + 1}"]'
                local_nodes.append(ident)
            if target_chunk == chunk:
                ident = f"CONT_IN_{edge_index}"
                declarations[ident] = f'{ident}["Продолжение из части {source_chunk + 1}"]'
                local_nodes.append(ident)

        local_set = set(local_nodes)
        for node in local_nodes:
            output.append("    " + wrap_mermaid_node(declarations[node]))
        for source, target, label in edges:
            if target in external_outputs:
                continue
            if source in local_set and target in local_set:
                suffix = f"|{label}|" if label else ""
                output.append(f"    {source} -->{suffix} {target}")
        for edge_index, source_chunk, target_chunk, source, target, label in boundary_edges:
            if source_chunk == chunk:
                suffix = f"|{label}|" if label else ""
                output.append(f"    {source} -->{suffix} CONT_OUT_{edge_index}")
            if target_chunk == chunk:
                output.append(f"    CONT_IN_{edge_index} --> {target}")
        for edge_index, (source, target, label) in enumerate(edges, 1):
            if target not in external_outputs or groups.get(source, 0) != chunk:
                continue
            suffix = f"|{label}|" if label else ""
            output.append(f"    {source} -->{suffix} ORIGINAL_OUT_{edge_index}")
        for assignment in assignments:
            match = re.match(r"class\s+([A-Z][A-Z0-9_]*)\s+(\w+);", assignment)
            if match and match.group(1) in local_set:
                output.append(f"    {assignment}")
        graphs.append("\n".join(output) + "\n")
    return graphs


def main() -> int:
    OUTPUT.mkdir(parents=True, exist_ok=True)
    item_mapping: dict[str, list[str]] = {}
    for item, split_thresholds in SPLITS.items():
        outputs: list[str] = []
        for source_index, thresholds in enumerate(split_thresholds, 1):
            source_path = SOURCE / f"{item}-part{source_index:02d}.mmd"
            header, assignments, declarations, edges = read_graph(source_path)
            node_groups = NODE_GROUPS.get(item, {}).get(source_index)
            if thresholds or node_groups:
                parts = render_split(
                    header, assignments, declarations, edges, thresholds,
                    node_groups,
                )
                for graph in parts:
                    name = f"{item}-part{len(outputs) + 1:02d}.mmd"
                    (OUTPUT / name).write_text(graph, encoding="utf-8", newline="\n")
                    outputs.append(name)
            else:
                name = f"{item}-part{len(outputs) + 1:02d}.mmd"
                (OUTPUT / name).write_text(source_path.read_text(encoding="utf-8"), encoding="utf-8", newline="\n")
                outputs.append(name)
        item_mapping[item] = outputs

    (OUTPUT / "diagram-parts.json").write_text(
        json.dumps({"items": item_mapping}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8", newline="\n",
    )
    print(f"Generated {sum(map(len, item_mapping.values()))} logical segments for {len(item_mapping)} items in {OUTPUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
