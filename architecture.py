"""Static Python dependency review. Never import the files being analyzed."""

import ast
from collections import defaultdict
import json


def module(path):
    return path.removesuffix(".py").replace("/", ".").removesuffix(".__init__")


def audit(files, changed, zones=None):
    zones = zones or {}
    names = {
        module(p): p for p in sorted(set(files) | set(changed)) if p.endswith(".py")
    }
    graph = {p: set() for p in names.values()}
    incoming = defaultdict(set)
    skipped = []
    for p in graph:
        if p not in files:
            continue
        try:
            tree = ast.parse(files[p])
        except (SyntaxError, ValueError, RecursionError):
            skipped.append(p)
            continue
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imports = [alias.name for alias in node.names]
            elif isinstance(node, ast.ImportFrom):
                base = p.split("/")[: -node.level] if node.level else []
                if node.module:
                    base.append(node.module)
                prefix = ".".join(base)
                imports = [
                    prefix + "." + a.name if prefix + "." + a.name in names else prefix
                    for a in node.names
                ]
            else:
                continue
            for name in imports:
                target = names.get(name)
                if target and target != p:
                    graph[p].add(target)
                    incoming[target].add(p)

    def closure(start, edges):
        seen = set(start)
        stack = list(seen)
        while stack:
            for dest in edges.get(stack.pop(), ()):
                if dest not in seen:
                    seen.add(dest)
                    stack.append(dest)
        return seen

    # Iterative Kosaraju traversal keeps deep import chains off the call stack.
    visited = set()
    order = []
    for root in graph:
        if root in visited:
            continue
        stack = [(root, False)]
        while stack:
            node, finished = stack.pop()
            if finished:
                order.append(node)
            elif node not in visited:
                visited.add(node)
                stack.append((node, True))
                stack.extend((child, False) for child in graph[node])
    cycles = []
    pending = set(graph)
    for root in reversed(order):
        if root not in pending:
            continue
        group = []
        stack = [root]
        pending.remove(root)
        while stack:
            node = stack.pop()
            group.append(node)
            for caller in incoming.get(node, ()):
                if caller in pending:
                    pending.remove(caller)
                    stack.append(caller)
        if len(group) > 1:
            cycles.append(sorted(group))
    cycles.sort()
    edges = [[p, q] for p in graph for q in sorted(graph[p])]
    return dict(
        edges=edges,
        cycles=cycles,
        skipped=skipped,
        affected=sorted(closure(changed, incoming) - set(changed)),
        deleted_dependencies=sorted(p for p in incoming if p not in files),
        crossings=[
            [p, q]
            for p, q in edges
            if p in zones and q in zones and zones[p] != zones[q]
        ],
        shared_dependencies={
            p: len(v) for p, v in sorted(incoming.items()) if len(v) >= 2
        },
    )


def graphviz(result):
    """Emit directed imports with affected callers and declared boundary crossings."""
    lines = ["digraph dependencies {", "rankdir=LR;", "node [shape=box];"]
    for path in result["affected"]:
        lines.append(f'{json.dumps(path)} [style=filled, fillcolor="#b8f3da"];')
    crossings = set(map(tuple, result["crossings"]))
    for a, b in result["edges"]:
        style = ' [color="#af471b",penwidth=2]' if (a, b) in crossings else ""
        lines.append(f"{json.dumps(a)} -> {json.dumps(b)}{style};")
    return "\n".join(lines + ["}"])
