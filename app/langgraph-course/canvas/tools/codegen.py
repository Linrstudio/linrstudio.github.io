"""LangGraph 画布原型：代码生成逻辑的参考实现.

把画布的图定义（JSON IR）转成可直接运行的 Python 代码。
生成规则（与画布页面内的生成按钮同一套规则）：
- State：TypedDict，字段可配 reducer（add_messages / operator.add / 无）
- 节点：普通函数节点（add_node）与路由节点（add_conditional_edges，不进 add_node）
- 边：add_edge；条件边：add_conditional_edges + path_map
- checkpointer：MemorySaver（可配 None）
- 每个生成文件自带 main() 演示：可直接 `python xxx.py` 跑通
"""
import json


def generate(ir: dict) -> str:
    out: list[str] = []
    state_name = ir["state_name"]
    fields = ir["state_fields"]
    nodes = ir["nodes"]
    helpers = ir.get("helpers", [])
    cond_edges = ir.get("conditional_edges", [])
    checkpointer = ir.get("checkpointer", "MemorySaver")

    use_add_messages = any(f.get("reducer") == "add_messages" for f in fields)
    use_operator_add = any(f.get("reducer") == "operator.add" for f in fields)
    body_text = "\n".join(line for n in nodes for line in n.get("body", []))
    use_interrupt = "interrupt(" in body_text
    demo_text = "\n".join(ir.get("demo", []))
    use_command = "Command(" in demo_text

    # ---- imports ----
    out.append("from typing import Annotated, TypedDict")
    out.append("")
    out.append("from langgraph.graph import StateGraph, START, END")
    if use_add_messages:
        out.append("from langgraph.graph.message import add_messages")
    if use_operator_add:
        out.append("import operator")
    if checkpointer == "MemorySaver":
        out.append("from langgraph.checkpoint.memory import MemorySaver")
    types_imports = []
    if use_interrupt:
        types_imports.append("interrupt")
    if use_command:
        types_imports.append("Command")
    if types_imports:
        out.append(f"from langgraph.types import {', '.join(types_imports)}")
    if any("re." in h.get("body", "") for h in helpers):
        out.append("import re")
    out.append("")
    out.append("")

    # ---- State ----
    out.append(f"# State：{ir.get('state_comment', '')}")
    out.append(f"class {state_name}(TypedDict):")
    for f in fields:
        reducer = f.get("reducer")
        comment = f"  # {f['comment']}" if f.get("comment") else ""
        if reducer == "add_messages":
            out.append(f"    {f['name']}: Annotated[{f['type']}, add_messages]{comment}")
        elif reducer == "operator.add":
            out.append(f"    {f['name']}: Annotated[{f['type']}, operator.add]{comment}")
        else:
            out.append(f"    {f['name']}: {f['type']}{comment}")
    out.append("")
    out.append("")

    # ---- helpers ----
    for h in helpers:
        out.append(f"# 辅助函数：{h.get('comment', h['name'])}")
        out.append(h["body"])
        out.append("")
        out.append("")

    # ---- node functions ----
    for n in nodes:
        kind_note = "路由函数" if n["kind"] == "router" else "节点"
        out.append(f"# {kind_note}：{n.get('label', n['id'])}")
        out.append(f"def {n['fn']}(state):")
        for line in n["body"]:
            out.append(f"    {line}" if line.strip() else "")
        out.append("")
        out.append("")

    # ---- graph wiring ----
    out.append("graph = StateGraph(%s)" % state_name)
    for n in nodes:
        if n["kind"] == "function":
            out.append(f"graph.add_node(\"{n['id']}\", {n['fn']})")
    out.append("")
    for src, dst in ir["edges"]:
        out.append(f"graph.add_edge({src}, \"{dst}\")" if src in ("START",) else
                   f"graph.add_edge(\"{src}\", {dst})" if dst in ("END",) else
                   f"graph.add_edge(\"{src}\", \"{dst}\")")
    for ce in cond_edges:
        src = ce["source"]
        src_expr = src if src in ("START",) else f"\"{src}\""
        mapping = ", ".join(f"\"{k}\": \"{v}\"" for k, v in ce["map"].items())
        out.append(f"graph.add_conditional_edges({src_expr}, {ce['router']}, {{{mapping}}})")
    out.append("")
    if checkpointer == "MemorySaver":
        out.append("app = graph.compile(checkpointer=MemorySaver())")
    else:
        out.append("app = graph.compile()")
    out.append("")
    out.append("")

    # ---- demo main ----
    out.append("def main():")
    for line in ir.get("demo", []):
        out.append(f"    {line}" if line.strip() else "")
    out.append("")
    out.append("")
    out.append("if __name__ == \"__main__\":")
    out.append("    main()")
    out.append("")
    return "\n".join(out)


def load_ir(path: str) -> dict:
    with open(path, encoding="utf-8") as f:
        return json.load(f)
