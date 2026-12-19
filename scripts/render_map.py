#!/usr/bin/env python3
"""Validate knowledge-map JSON and render a self-contained interactive HTML map."""

from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any


NODE_TYPES = {"concept", "principle", "method", "tool", "practice", "milestone"}
IMPORTANCE = {"required", "recommended", "optional"}
DIFFICULTY = {"beginner", "intermediate", "advanced"}
STATUSES = {"not_started", "learning", "mastered", "confused", "deep_dive", "skipped"}
RELATIONS = {"prerequisite", "contains", "parallel", "contrast", "application", "advanced"}
PLACEHOLDER = "/*__MAP_DATA__*/{}"
FOCUS_PLACEHOLDER = "/*__MAP_FOCUS__*/null"


def _dict(value: Any, where: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError(f"{where} 必须是对象")
    return value


def _list(value: Any, where: str) -> list[Any]:
    if not isinstance(value, list):
        raise ValueError(f"{where} 必须是数组")
    return value


def _detect_cycle(node_ids: set[str], edges: list[dict[str, Any]], relation: str) -> str | None:
    graph: dict[str, list[str]] = defaultdict(list)
    for edge in edges:
        if edge["relation"] == relation:
            graph[edge["source"]].append(edge["target"])

    visiting: set[str] = set()
    visited: set[str] = set()

    def visit(node_id: str) -> str | None:
        if node_id in visiting:
            return node_id
        if node_id in visited:
            return None
        visiting.add(node_id)
        for target in graph.get(node_id, []):
            cycle = visit(target)
            if cycle:
                return cycle
        visiting.remove(node_id)
        visited.add(node_id)
        return None

    for node_id in node_ids:
        cycle = visit(node_id)
        if cycle:
            return cycle
    return None


def validate_map(data: Any) -> tuple[dict[str, Any], list[str]]:
    data = _dict(data, "顶层数据")
    warnings: list[str] = []

    if not isinstance(data.get("title"), str) or not data["title"].strip():
        raise ValueError("title 必须是非空字符串")

    nodes = _list(data.get("nodes"), "nodes")
    edges = _list(data.get("edges"), "edges")
    stages = _list(data.get("stages"), "stages")
    if not nodes:
        raise ValueError("nodes 不能为空")

    node_ids: set[str] = set()
    normalized_nodes: list[dict[str, Any]] = []
    required_fields = ("id", "label", "level", "type", "importance", "difficulty", "summary", "mastery")

    for index, raw_node in enumerate(nodes):
        where = f"nodes[{index}]"
        node = dict(_dict(raw_node, where))
        for field in required_fields:
            if field not in node:
                raise ValueError(f"{where} 缺少字段 {field}")
        node_id = node["id"]
        if not isinstance(node_id, str) or not node_id.strip():
            raise ValueError(f"{where}.id 必须是非空字符串")
        if node_id in node_ids:
            raise ValueError(f"节点编号重复：{node_id}")
        node_ids.add(node_id)
        if not isinstance(node["label"], str) or not node["label"].strip():
            raise ValueError(f"{where}.label 必须是非空字符串")
        if node["level"] not in {1, 2, 3, 4}:
            raise ValueError(f"{where}.level 只能是 1、2、3、4")
        if node["type"] not in NODE_TYPES:
            raise ValueError(f"{where}.type 无效：{node['type']}")
        if node["importance"] not in IMPORTANCE:
            raise ValueError(f"{where}.importance 无效：{node['importance']}")
        if node["difficulty"] not in DIFFICULTY:
            raise ValueError(f"{where}.difficulty 无效：{node['difficulty']}")
        node.setdefault("status", "not_started")
        if node["status"] not in STATUSES:
            raise ValueError(f"{where}.status 无效：{node['status']}")
        if not isinstance(node["summary"], str) or not node["summary"].strip():
            raise ValueError(f"{where}.summary 必须是非空字符串")
        if not isinstance(node["mastery"], str) or not node["mastery"].strip():
            raise ValueError(f"{where}.mastery 必须是非空字符串")
        if len(node["summary"]) > 30:
            warnings.append(f"{node_id} 的 summary 超过 30 字，建议精简")
        if not node["mastery"].lstrip().startswith("能"):
            warnings.append(f"{node_id} 的 mastery 建议改成可验证的“能……”表述")
        if "order" in node and (not isinstance(node["order"], int) or node["order"] < 1):
            raise ValueError(f"{where}.order 必须是正整数")
        normalized_nodes.append(node)

    normalized_edges: list[dict[str, Any]] = []
    seen_edges: set[tuple[str, str, str]] = set()
    for index, raw_edge in enumerate(edges):
        where = f"edges[{index}]"
        edge = dict(_dict(raw_edge, where))
        for field in ("source", "target", "relation"):
            if field not in edge:
                raise ValueError(f"{where} 缺少字段 {field}")
        if edge["source"] not in node_ids or edge["target"] not in node_ids:
            raise ValueError(f"{where} 引用了不存在的节点：{edge['source']} → {edge['target']}")
        if edge["source"] == edge["target"]:
            raise ValueError(f"{where} 不允许自环：{edge['source']}")
        if edge["relation"] not in RELATIONS:
            raise ValueError(f"{where}.relation 无效：{edge['relation']}")
        signature = (edge["source"], edge["target"], edge["relation"])
        if signature in seen_edges:
            warnings.append(f"重复关系已忽略：{signature[0]} → {signature[1]}（{signature[2]}）")
            continue
        seen_edges.add(signature)
        normalized_edges.append(edge)

    for relation in ("contains", "prerequisite"):
        cycle = _detect_cycle(node_ids, normalized_edges, relation)
        if cycle:
            raise ValueError(f"{relation} 关系存在循环，涉及节点 {cycle}")

    stage_ids: set[str] = set()
    normalized_stages: list[dict[str, Any]] = []
    for index, raw_stage in enumerate(stages):
        where = f"stages[{index}]"
        stage = dict(_dict(raw_stage, where))
        for field in ("id", "title", "node_ids"):
            if field not in stage:
                raise ValueError(f"{where} 缺少字段 {field}")
        if stage["id"] in stage_ids:
            raise ValueError(f"阶段编号重复：{stage['id']}")
        stage_ids.add(stage["id"])
        refs = _list(stage["node_ids"], f"{where}.node_ids")
        missing = [node_id for node_id in refs if node_id not in node_ids]
        if missing:
            raise ValueError(f"{where}.node_ids 引用了不存在的节点：{missing}")
        normalized_stages.append(stage)

    for node in normalized_nodes:
        if node.get("stage_id") and node["stage_id"] not in stage_ids:
            raise ValueError(f"节点 {node['id']} 引用了不存在的阶段 {node['stage_id']}")

    for node_id in data.get("next_nodes", []):
        if node_id not in node_ids:
            raise ValueError(f"next_nodes 引用了不存在的节点：{node_id}")

    for index, item in enumerate(data.get("self_check", [])):
        item = _dict(item, f"self_check[{index}]")
        if "question" not in item or "answer" not in item:
            raise ValueError(f"self_check[{index}] 需要 question 和 answer")

    data = dict(data)
    data["nodes"] = normalized_nodes
    data["edges"] = normalized_edges
    data["stages"] = normalized_stages
    return data, warnings


def render_html(data: dict[str, Any], template_path: Path, focus: str | None = None) -> str:
    template = template_path.read_text(encoding="utf-8")
    if template.count(PLACEHOLDER) != 1:
        raise ValueError(f"HTML 模板必须且只能包含一个占位符 {PLACEHOLDER}")
    if template.count(FOCUS_PLACEHOLDER) != 1:
        raise ValueError(f"HTML 模板必须且只能包含一个占位符 {FOCUS_PLACEHOLDER}")
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    payload = (
        payload.replace("&", "\\u0026")
        .replace("<", "\\u003c")
        .replace(">", "\\u003e")
        .replace("\u2028", "\\u2028")
        .replace("\u2029", "\\u2029")
    )
    html = template.replace(PLACEHOLDER, payload)
    focus_payload = json.dumps(focus, ensure_ascii=False) if focus else "null"
    return html.replace(FOCUS_PLACEHOLDER, focus_payload)


def main() -> int:
    parser = argparse.ArgumentParser(description="验证知识地图 JSON，并生成离线交互式 HTML")
    parser.add_argument("--data", required=True, help="知识地图 JSON 文件")
    parser.add_argument("--output", help="输出 HTML 文件；--validate-only 时不需要")
    parser.add_argument("--template", help="自定义 HTML 模板；默认使用 Skill 内置模板")
    parser.add_argument("--focus", help="生成后默认进入局部视图，以该节点编号为中心")
    parser.add_argument("--validate-only", action="store_true", help="只验证 JSON，不生成 HTML")
    args = parser.parse_args()

    data_path = Path(args.data).expanduser().resolve()
    if not data_path.is_file():
        parser.error(f"找不到数据文件：{data_path}")
    if not args.validate_only and not args.output:
        parser.error("生成 HTML 时必须提供 --output")

    try:
        with data_path.open("r", encoding="utf-8-sig") as handle:
            raw_data = json.load(handle)
        data, warnings = validate_map(raw_data)
        focus = args.focus.strip() if args.focus else None
        if focus and focus not in {node["id"] for node in data["nodes"]}:
            raise ValueError(f"--focus 引用了不存在的节点：{focus}")

        if not args.validate_only:
            skill_dir = Path(__file__).resolve().parent.parent
            template_path = (
                Path(args.template).expanduser().resolve()
                if args.template
                else skill_dir / "assets" / "knowledge-map-template.html"
            )
            if not template_path.is_file():
                raise ValueError(f"找不到 HTML 模板：{template_path}")
            html = render_html(data, template_path, focus=focus)
            output_path = Path(args.output).expanduser().resolve()
            output_path.parent.mkdir(parents=True, exist_ok=True)
            output_path.write_text(html, encoding="utf-8")
            print(f"已生成：{output_path}" + (f"（默认局部视图：{focus}）" if focus else ""))

        mastered = sum(node["status"] == "mastered" for node in data["nodes"])
        print(
            f"验证通过：{len(data['nodes'])} 个节点，{len(data['edges'])} 条关系，"
            f"{len(data['stages'])} 个阶段；已掌握 {mastered} 个节点。"
        )
        for warning in warnings:
            print(f"提醒：{warning}")
        return 0
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        print(f"无法读取 JSON：{exc}", file=sys.stderr)
        return 2
    except (ValueError, OSError) as exc:
        print(f"生成失败：{exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
