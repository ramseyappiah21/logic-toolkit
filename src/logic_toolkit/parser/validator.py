"""Syntax validation helpers for propositional formulas."""

from __future__ import annotations

from dataclasses import dataclass

from .ast_nodes import ASTNode
from .parser import ParseError, parse_formula


@dataclass
class ValidationResult:
    """Outcome of validating a formula string."""

    ok: bool
    ast: ASTNode | None = None
    error: str = ""
    position: int = -1
    suggestion: str = ""
    variables: list[str] | None = None


def validate_formula(text: str) -> ValidationResult:
    """Validate *text* and return a structured result (never raises)."""
    try:
        ast = parse_formula(text)
        vars_sorted = sorted(ast.variables())
        return ValidationResult(ok=True, ast=ast, variables=vars_sorted)
    except ParseError as exc:
        return ValidationResult(
            ok=False,
            error=exc.message,
            position=exc.position,
            suggestion=exc.suggestion,
        )
