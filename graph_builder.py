"""Построение графа связей ресурсов по общим ключевым терминам."""

from __future__ import annotations

import re
from typing import Any, Dict, List, Set, Tuple


def _node_id(title: str, idx: int) -> str:
    slug = re.sub(r"[^0-9A-Za-zА-Яа-яЁё_]+", "_", title).strip("_")
    if not slug:
        slug = f"site_{idx}"
    if slug[0].isdigit():
        slug = f"n_{slug}"
    return slug[:60]


def build_edges(
    resources: List[Dict[str, Any]],
    min_shared: int = 2,
) -> List[Tuple[int, int, List[str]]]:
    """Ребро, если число общих терминов >= min_shared."""
    term_sets: List[Set[str]] = [set(r.get("terms") or []) for r in resources]
    edges: List[Tuple[int, int, List[str]]] = []
    n = len(resources)
    for i in range(n):
        for j in range(i + 1, n):
            shared = sorted(term_sets[i] & term_sets[j])
            if len(shared) >= min_shared:
                edges.append((i, j, shared))
    return edges


def to_dot(
    resources: List[Dict[str, Any]],
    edges: List[Tuple[int, int, List[str]]],
    graph_name: str = "metallurgy",
) -> str:
    lines = [
        f"graph {graph_name} {{",
        '  graph [overlap=false, splines=true];',
        '  node [shape=box, fontsize=10];',
        "",
    ]

    ids = []
    for i, res in enumerate(resources):
        nid = _node_id(res.get("title") or f"site_{i}", i)
        ids.append(nid)
        label = (res.get("title") or nid).replace('"', "'")
        # короткий список терминов в tooltip-комментарии
        terms = ", ".join((res.get("terms") or [])[:8])
        lines.append(f'  {nid} [label="{label}"];')
        lines.append(f'  // terms: {terms}')

    lines.append("")
    for i, j, shared in edges:
        weight = len(shared)
        sample = ", ".join(shared[:5]).replace('"', "'")
        lines.append(
            f'  {ids[i]} -- {ids[j]} [label="{weight}", tooltip="{sample}"];'
        )

    lines.append("}")
    return "\n".join(lines) + "\n"


def summarize(resources: List[Dict[str, Any]], edges: List[Tuple[int, int, List[str]]]) -> Dict[str, int]:
    return {
        "resources": len(resources),
        "edges": len(edges),
        "avg_terms": round(
            sum(len(r.get("terms") or []) for r in resources) / max(len(resources), 1), 1
        ),
    }
