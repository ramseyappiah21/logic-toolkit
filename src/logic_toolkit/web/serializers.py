"""Convert engine result objects into JSON-friendly dicts."""

from __future__ import annotations

from typing import Any

from ..modules.cnf import CNFResult
from ..modules.equivalence import EquivalenceResult
from ..modules.predicate import PredicateTranslation
from ..modules.proof import ProofResult
from ..modules.resolution import ResolutionResult
from ..modules.sat_solver import SATResult
from ..modules.truth_table import TruthTableResult
from ..parser.validator import ValidationResult


def serialize_validation(data: ValidationResult) -> dict[str, Any]:
    return {
        "ok": data.ok,
        "error": data.error,
        "position": data.position,
        "suggestion": data.suggestion,
        "variables": data.variables or [],
    }


def serialize_truth_table(data: TruthTableResult) -> dict[str, Any]:
    rows = []
    for row in data.rows:
        rows.append(
            {
                **{v: bool(row[v]) for v in data.variables},
                "result": bool(row["result"]),
            }
        )
    return {
        "formula": data.formula,
        "variables": data.variables,
        "rows": rows,
        "results": [bool(r) for r in data.results],
        "classification": data.classification,
        "explanation": data.explanation,
    }


def serialize_equivalence(data: EquivalenceResult) -> dict[str, Any]:
    return {
        "formula_a": data.formula_a,
        "formula_b": data.formula_b,
        "equivalent": data.equivalent,
        "variables": data.variables,
        "differing_rows": data.differing_rows,
        "explanation": data.explanation,
        "table_a": serialize_truth_table(data.table_a),
        "table_b": serialize_truth_table(data.table_b),
    }


def serialize_cnf(data: CNFResult) -> dict[str, Any]:
    return {
        "original": data.original,
        "cnf": data.cnf,
        "dnf": data.dnf,
        "steps": [
            {"description": s.description, "before": s.before, "after": s.after}
            for s in data.steps
        ],
        "explanation": data.explanation,
    }


def serialize_resolution(data: ResolutionResult) -> dict[str, Any]:
    return {
        "premises": data.premises,
        "conclusion": data.conclusion,
        "valid": data.valid,
        "status": data.status,
        "clauses": [sorted(c) for c in data.clauses],
        "steps": [
            {
                "index": s.index,
                "clause1": sorted(s.clause1),
                "clause2": sorted(s.clause2),
                "resolvent": sorted(s.resolvent),
                "pivot": s.pivot,
            }
            for s in data.steps
        ],
        "proof_tree": data.proof_tree,
        "explanation": data.explanation,
    }


def serialize_sat(data: SATResult) -> dict[str, Any]:
    return {
        "formula": data.formula,
        "satisfiable": data.satisfiable,
        "status": data.status,
        "assignment": data.assignment,
        "steps": data.steps,
        "engine": data.engine,
        "explanation": data.explanation,
    }


def serialize_predicate(data: PredicateTranslation) -> dict[str, Any]:
    return {
        "english": data.english,
        "formula": data.formula,
        "editable": data.editable,
        "notes": data.notes,
        "explanation": data.explanation,
        "matched_pattern": data.matched_pattern,
    }


def serialize_proof(data: ProofResult) -> dict[str, Any]:
    return {
        "goal": data.goal,
        "method": data.method,
        "success": data.success,
        "steps": [
            {
                "index": s.index,
                "statement": s.statement,
                "justification": s.justification,
            }
            for s in data.steps
        ],
        "proof_tree": data.proof_tree,
        "theorem": data.theorem,
        "explanation": data.explanation,
    }
