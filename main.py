#!/usr/bin/env python3
"""Лабораторная №1: граф металлургических веб-ресурсов (DOT)."""

from __future__ import annotations

import argparse
import json
import sys
import warnings
from pathlib import Path

warnings.filterwarnings("ignore", message="urllib3 v2 only supports OpenSSL")

from collector import collect_resources
from graph_builder import build_edges, summarize, to_dot
from seeds import SEED_URLS


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Сбор металлургических ресурсов и построение DOT-графа по общим терминам",
    )
    parser.add_argument(
        "--min-shared",
        type=int,
        default=2,
        help="Минимум общих терминов для ребра (по умолчанию 2)",
    )
    parser.add_argument(
        "--top-terms",
        type=int,
        default=25,
        help="Сколько терминов брать с каждой страницы",
    )
    parser.add_argument(
        "--out",
        default="output",
        help="Папка для JSON и DOT",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=0,
        help="Ограничить число seed-URL (0 = все)",
    )
    parser.add_argument(
        "--render",
        action="store_true",
        help="Попробовать отрисовать SVG через graphviz (если установлен dot)",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    urls = list(SEED_URLS)
    if args.limit and args.limit > 0:
        urls = urls[: args.limit]

    print(f"Загружаю {len(urls)} ресурсов...")
    resources = collect_resources(urls, top_n=args.top_terms)
    if len(resources) < 25:
        print(
            f"Собрано только {len(resources)} ресурсов (нужно ≥25).",
            file=sys.stderr,
        )

    edges = build_edges(resources, min_shared=args.min_shared)
    stats = summarize(resources, edges)
    dot = to_dot(resources, edges)

    json_path = out_dir / "metallurgy_graph.json"
    dot_path = out_dir / "metallurgy_graph.dot"

    payload = {
        "stats": stats,
        "min_shared": args.min_shared,
        "resources": resources,
        "edges": [
            {
                "source": resources[i]["title"],
                "target": resources[j]["title"],
                "shared_terms": shared,
            }
            for i, j, shared in edges
        ],
    }
    json_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    dot_path.write_text(dot, encoding="utf-8")

    print(f"Ресурсов: {stats['resources']}, рёбер: {stats['edges']}, ср. терминов: {stats['avg_terms']}")
    print(f"JSON: {json_path}")
    print(f"DOT:  {dot_path}")

    if args.render:
        try:
            from graphviz import Source

            src = Source(dot)
            svg_path = out_dir / "metallurgy_graph"
            out = src.render(filename=str(svg_path), format="svg", cleanup=True)
            print(f"SVG:  {out}")
        except Exception as exc:  # noqa: BLE001
            print(f"Render skip: {exc}", file=sys.stderr)

    return 0 if stats["resources"] >= 25 else 2


if __name__ == "__main__":
    raise SystemExit(main())
