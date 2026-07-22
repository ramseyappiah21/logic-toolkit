"""Module 2 – Logical Equivalence Checker."""

from __future__ import annotations

from dataclasses import dataclass
from itertools import product

from ..parser.ast_nodes import ASTNode, evaluate
from ..parser.parser import parse_formula
from .truth_table import TruthTableResult, generate_truth_table


@dataclass
class EquivalenceResult:
    """Result of comparing two formulas for logical equivalence."""

    formula_a: str
    formula_b: str
    equivalent: bool
    variables: list[str]
    table_a: TruthTableResult
    table_b: TruthTableResult
    differing_rows: list[dict]
    explanation: str


def check_equivalence(
    formula_a: str | ASTNode,
    formula_b: str | ASTNode,
) -> EquivalenceResult:
    """
    Compare two formulas by evaluating them on the shared variable set.

    Two formulas are equivalent iff they agree on every truth assignment
    over the union of their variables.
    """
    ast_a = parse_formula(formula_a) if isinstance(formula_a, str) else formula_a
    ast_b = parse_formula(formula_b) if isinstance(formula_b, str) else formula_b
    text_a = formula_a if isinstance(formula_a, str) else str(ast_a)
    text_b = formula_b if isinstance(formula_b, str) else str(ast_b)

    variables = sorted(ast_a.variables() | ast_b.variables())
    table_a = generate_truth_table(ast_a)
    table_b = generate_truth_table(ast_b)

    differing: list[dict] = []
    if not variables:
        val_a = evaluate(ast_a, {})
        val_b = evaluate(ast_b, {})
        if val_a != val_b:
            differing.append({"A": val_a, "B": val_b})
    else:
        for combo in product([False, True], repeat=len(variables)):
            assignment = dict(zip(variables, combo))
            val_a = evaluate(ast_a, assignment)
            val_b = evaluate(ast_b, assignment)
            if val_a != val_b:
                differing.append({**assignment, "A": val_a, "B": val_b})

    equivalent = len(differing) == 0
    if equivalent:
        explanation = (
            f"«{text_a}» and «{text_b}» are LOGICALLY EQUIVALENT.\n\n"
            f"Both formulas produce identical truth values for all "
            f"{2 ** len(variables) if variables else 1} assignments over "
            f"variables {{{', '.join(variables) or '∅'}}}.\n\n"
            "Classic example: P → Q is equivalent to ¬P ∨ Q "
            "(material implication expansion)."
        )
    else:
        sample = differing[0]
        assign_bits = ", ".join(
            f"{v}={'T' if sample[v] else 'F'}" for v in variables if v in sample
        )
        explanation = (
            f"«{text_a}» and «{text_b}» are NOT EQUIVALENT.\n\n"
            f"They disagree on {len(differing)} assignment(s). "
            f"First counter-example: {{{assign_bits}}} where "
            f"A={'T' if sample['A'] else 'F'} but "
            f"B={'T' if sample['B'] else 'F'}.\n\n"
            "Two formulas are equivalent only when their truth columns match "
            "for every row of the combined truth table."
        )

    return EquivalenceResult(
        formula_a=text_a,
        formula_b=text_b,
        equivalent=equivalent,
        variables=variables,
        table_a=table_a,
        table_b=table_b,
        differing_rows=differing,
        explanation=explanation,
    )
