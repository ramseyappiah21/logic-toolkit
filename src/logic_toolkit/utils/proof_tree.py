"""Proof-tree visualisation helpers (Graphviz + ASCII fallback)."""

from __future__ import annotations

from pathlib import Path


def render_graphviz_tree(
    nodes: list[tuple[str, str]],
    edges: list[tuple[str, str]],
    output_path: str | Path | None = None,
) -> str:
    """
    Render a simple directed tree.

    *nodes*: list of (id, label)
    *edges*: list of (parent_id, child_id)

    Returns DOT source. If Graphviz Python package + binary are available
    and *output_path* is set, also writes a PNG/SVG.
    """
    lines = ["digraph ProofTree {", "  rankdir=TB;", '  node [shape=box, fontname="Helvetica"];']
    for nid, label in nodes:
        safe = label.replace('"', '\\"')
        lines.append(f'  "{nid}" [label="{safe}"];')
    for parent, child in edges:
        lines.append(f'  "{parent}" -> "{child}";')
    lines.append("}")
    dot = "\n".join(lines)

    if output_path:
        path = Path(output_path)
        try:
            from graphviz import Source

            src = Source(dot)
            fmt = path.suffix.lstrip(".") or "png"
            src.render(filename=path.with_suffix("").name, directory=str(path.parent), format=fmt, cleanup=True)
        except Exception:
            path.with_suffix(".dot").write_text(dot, encoding="utf-8")
    return dot


def ascii_tree_from_steps(steps: list[str]) -> str:
    """Build a simple vertical ASCII tree from ordered step labels."""
    if not steps:
        return "(empty)"
    lines = [steps[0]]
    for i, step in enumerate(steps[1:], 1):
        prefix = "│  " * (i - 1) + "└─ "
        lines.append(prefix + step)
    return "\n".join(lines)
