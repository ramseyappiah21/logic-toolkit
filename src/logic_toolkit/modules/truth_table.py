"""Module 1 – Truth Table Generator."""

from __future__ import annotations

import csv
import io
from dataclasses import dataclass, field
from itertools import product
from typing import Literal

from ..parser.ast_nodes import ASTNode, evaluate
from ..parser.parser import parse_formula

Classification = Literal["tautology", "contradiction", "contingency"]


@dataclass
class TruthTableResult:
    """Complete truth table with classification and explanation."""

    formula: str
    variables: list[str]
    rows: list[dict[str, bool]]  # each row: var→bool plus "result"
    results: list[bool]
    classification: Classification
    explanation: str
    ast: ASTNode | None = field(default=None, repr=False)

    @property
    def is_tautology(self) -> bool:
        return self.classification == "tautology"

    @property
    def is_contradiction(self) -> bool:
        return self.classification == "contradiction"


def generate_truth_table(formula: str | ASTNode) -> TruthTableResult:
    """Build the full truth table for *formula*."""
    if isinstance(formula, str):
        text = formula
        ast = parse_formula(formula)
    else:
        ast = formula
        text = str(ast)

    variables = sorted(ast.variables())
    rows: list[dict[str, bool]] = []
    results: list[bool] = []

    if not variables:
        # Constant-like edge case (should not happen with our grammar)
        val = evaluate(ast, {})
        rows.append({"result": val})
        results.append(val)
    else:
        for combo in product([False, True], repeat=len(variables)):
            assignment = dict(zip(variables, combo))
            val = evaluate(ast, assignment)
            row = {**assignment, "result": val}
            rows.append(row)
            results.append(val)

    if all(results):
        classification: Classification = "tautology"
        explanation = (
            f"The formula «{text}» is a TAUTOLOGY: it evaluates to True "
            f"under every one of the {len(results)} truth assignments."
        )
    elif not any(results):
        classification = "contradiction"
        explanation = (
            f"The formula «{text}» is a CONTRADICTION: it evaluates to False "
            f"under every one of the {len(results)} truth assignments."
        )
    else:
        classification = "contingency"
        true_count = sum(1 for r in results if r)
        explanation = (
            f"The formula «{text}» is a CONTINGENCY: it is True in "
            f"{true_count} of {len(results)} assignments and False in the rest."
        )

    return TruthTableResult(
        formula=text,
        variables=variables,
        rows=rows,
        results=results,
        classification=classification,
        explanation=explanation,
        ast=ast,
    )


def truth_table_to_csv(result: TruthTableResult) -> str:
    """Serialise a truth table to CSV text."""
    buf = io.StringIO()
    headers = result.variables + [result.formula]
    writer = csv.writer(buf)
    writer.writerow(headers)
    for row in result.rows:
        cells = [("T" if row[v] else "F") for v in result.variables]
        cells.append("T" if row["result"] else "F")
        writer.writerow(cells)
    return buf.getvalue()


def truth_table_to_rows_display(result: TruthTableResult) -> list[list[str]]:
    """Return display rows (header + data) using T/F."""
    header = result.variables + [result.formula]
    data = [header]
    for row in result.rows:
        cells = [("T" if row[v] else "F") for v in result.variables]
        cells.append("T" if row["result"] else "F")
        data.append(cells)
    return data
