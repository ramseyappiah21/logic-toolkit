"""Module 4 – Resolution Theorem Prover."""

from __future__ import annotations

from dataclasses import dataclass, field

from ..parser.ast_nodes import ASTNode, UnaryOp, Op
from ..parser.parser import parse_formula
from .cnf import convert_to_cnf, to_clause_set


@dataclass
class ResolutionStep:
    """One resolvent derivation."""

    clause1: set[str]
    clause2: set[str]
    resolvent: set[str]
    pivot: str
    index: int


@dataclass
class ResolutionResult:
    """Outcome of attempting a resolution proof."""

    premises: list[str]
    conclusion: str
    valid: bool
    status: str  # Valid | Invalid | Unsatisfiable
    clauses: list[set[str]]
    steps: list[ResolutionStep] = field(default_factory=list)
    proof_tree: str = ""
    explanation: str = ""


def _negate(formula: str | ASTNode) -> ASTNode:
    ast = parse_formula(formula) if isinstance(formula, str) else formula
    return UnaryOp(Op.NOT, ast.copy())


def _fmt_clause(clause: set[str]) -> str:
    if not clause:
        return "□"  # empty clause
    return "{" + ", ".join(sorted(clause)) + "}"


def prove_by_resolution(
    premises: list[str],
    conclusion: str,
) -> ResolutionResult:
    """
    Prove *conclusion* from *premises* via refutation resolution.

    Method: convert premises ∧ ¬conclusion to CNF, then resolve until
    the empty clause is derived (VALID) or saturation with no empty clause
    (INVALID).
    """
    if not premises:
        premises = []

    # Build CNF of premises ∪ {¬conclusion}
    all_asts: list[ASTNode] = []
    for p in premises:
        all_asts.append(parse_formula(p))
    all_asts.append(_negate(conclusion))

    clause_list: list[set[str]] = []
    for ast in all_asts:
        cnf = convert_to_cnf(ast, include_dnf=False)
        clause_list.extend(to_clause_set(cnf.cnf_ast))

    # Deduplicate while preserving order
    unique: list[set[str]] = []
    seen: set[frozenset[str]] = set()
    for c in clause_list:
        key = frozenset(c)
        if key not in seen:
            seen.add(key)
            unique.append(set(c))

    steps: list[ResolutionStep] = []
    clauses = [set(c) for c in unique]
    derived: set[frozenset[str]] = {frozenset(c) for c in clauses}

    # Check if already unsatisfiable (empty clause present)
    if any(len(c) == 0 for c in clauses):
        return ResolutionResult(
            premises=premises,
            conclusion=conclusion,
            valid=True,
            status="Unsatisfiable",
            clauses=clauses,
            steps=steps,
            proof_tree=_build_tree(clauses, steps, True),
            explanation=(
                "The clause set already contains the empty clause □. "
                "The premises with ¬conclusion are unsatisfiable, so the "
                "argument is VALID."
            ),
        )

    changed = True
    step_idx = 0
    max_iterations = 5000

    while changed and step_idx < max_iterations:
        changed = False
        snapshot = list(clauses)
        n = len(snapshot)
        for i in range(n):
            for j in range(i + 1, n):
                resolvents = _resolve(snapshot[i], snapshot[j])
                for pivot, resolvent in resolvents:
                    key = frozenset(resolvent)
                    if key in derived:
                        continue
                    # Tautology filter: clause contains complementary literals
                    if _is_tautology_clause(resolvent):
                        continue
                    step_idx += 1
                    steps.append(
                        ResolutionStep(
                            clause1=set(snapshot[i]),
                            clause2=set(snapshot[j]),
                            resolvent=set(resolvent),
                            pivot=pivot,
                            index=step_idx,
                        )
                    )
                    clauses.append(set(resolvent))
                    derived.add(key)
                    changed = True
                    if len(resolvent) == 0:
                        tree = _build_tree(clauses, steps, True)
                        return ResolutionResult(
                            premises=premises,
                            conclusion=conclusion,
                            valid=True,
                            status="Valid",
                            clauses=clauses,
                            steps=steps,
                            proof_tree=tree,
                            explanation=(
                                f"Derived the empty clause □ after {step_idx} "
                                f"resolution step(s).\n\n"
                                f"Premises: {premises or '(none)'}\n"
                                f"Conclusion: {conclusion}\n\n"
                                "By refutation: premises ∧ ¬conclusion is "
                                "unsatisfiable ⇒ the conclusion logically "
                                "follows from the premises (VALID)."
                            ),
                        )

    tree = _build_tree(clauses, steps, False)
    return ResolutionResult(
        premises=premises,
        conclusion=conclusion,
        valid=False,
        status="Invalid",
        clauses=clauses,
        steps=steps,
        proof_tree=tree,
        explanation=(
            f"Saturation reached after {len(steps)} resolution step(s) "
            f"without deriving □.\n\n"
            f"Premises: {premises or '(none)'}\n"
            f"Conclusion: {conclusion}\n\n"
            "The conclusion does NOT follow from the premises (INVALID)."
        ),
    )


def _complement(lit: str) -> str:
    return lit[1:] if lit.startswith("~") else f"~{lit}"


def _is_tautology_clause(clause: set[str]) -> bool:
    for lit in clause:
        if _complement(lit) in clause:
            return True
    return False


def _resolve(c1: set[str], c2: set[str]) -> list[tuple[str, set[str]]]:
    """Return list of (pivot_literal, resolvent) for complementary pairs."""
    results: list[tuple[str, set[str]]] = []
    for lit in c1:
        comp = _complement(lit)
        if comp in c2:
            resolvent = (c1 - {lit}) | (c2 - {comp})
            results.append((lit, resolvent))
    return results


def _build_tree(
    clauses: list[set[str]],
    steps: list[ResolutionStep],
    success: bool,
) -> str:
    """ASCII proof tree / derivation trace."""
    lines = ["Resolution Derivation", "=" * 40]
    lines.append("Initial clauses:")
    for i, c in enumerate(clauses[: max(1, len(clauses) - len(steps))], 1):
        # Show only initial set approximately
        pass
    # Better: show all initial clauses before steps
    initial_count = len(clauses) - len(steps)
    for i, c in enumerate(clauses[:initial_count], 1):
        lines.append(f"  C{i}: {_fmt_clause(c)}")
    lines.append("")
    lines.append("Resolution steps:")
    for s in steps:
        lines.append(
            f"  [{s.index}] Resolve {_fmt_clause(s.clause1)} with "
            f"{_fmt_clause(s.clause2)} on {s.pivot} / {_complement(s.pivot)}"
        )
        lines.append(f"       ⊢ {_fmt_clause(s.resolvent)}")
    lines.append("")
    lines.append("Result: " + ("□ derived — VALID" if success else "No □ — INVALID"))
    return "\n".join(lines)
