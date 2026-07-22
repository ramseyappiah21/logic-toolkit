"""Module 5 – DPLL SAT Solver (with optional Z3 / MiniSAT hooks)."""

from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass, field

from ..parser.ast_nodes import ASTNode
from ..parser.parser import parse_formula
from .cnf import convert_to_cnf, to_clause_set


@dataclass
class SATResult:
    """Outcome of a SAT query."""

    formula: str
    satisfiable: bool
    status: str  # SAT | UNSAT
    assignment: dict[str, bool]
    steps: list[str] = field(default_factory=list)
    engine: str = "DPLL"
    explanation: str = ""


def solve_sat(formula: str | ASTNode, engine: str = "DPLL") -> SATResult:
    """
    Decide satisfiability of *formula*.

    Engines:
      - DPLL (always available)
      - Z3 (optional, if z3-solver installed)
      - MiniSAT (optional stub / subprocess if minisat on PATH)
    """
    text = formula if isinstance(formula, str) else str(formula)
    ast = parse_formula(formula) if isinstance(formula, str) else formula
    engine_u = engine.upper()

    if engine_u == "Z3":
        return _solve_z3(text, ast)
    if engine_u in {"MINISAT", "MINI SAT"}:
        return _solve_minisat(text, ast)
    return _solve_dpll(text, ast)


def _solve_dpll(text: str, ast: ASTNode) -> SATResult:
    cnf = convert_to_cnf(ast, include_dnf=False)
    clauses = [set(c) for c in to_clause_set(cnf.cnf_ast)]
    steps: list[str] = [f"CNF: {cnf.cnf}", f"Clauses: {[_fmt(c) for c in clauses]}"]

    # Collect variables
    variables: set[str] = set()
    for clause in clauses:
        for lit in clause:
            variables.add(lit[1:] if lit.startswith("~") else lit)

    sat, assignment = dpll(clauses, {}, sorted(variables), steps)

    if sat:
        # Ensure all variables appear
        full = {v: assignment.get(v, False) for v in sorted(variables)}
        assign_str = "\n".join(f"  {v} = {full[v]}" for v in full)
        return SATResult(
            formula=text,
            satisfiable=True,
            status="SAT",
            assignment=full,
            steps=steps,
            engine="DPLL",
            explanation=(
                f"Formula «{text}» is SATISFIABLE (SAT).\n\n"
                f"One satisfying assignment:\n{assign_str}\n\n"
                "DPLL used unit propagation, pure-literal elimination, "
                "and chronological backtracking."
            ),
        )

    return SATResult(
        formula=text,
        satisfiable=False,
        status="UNSAT",
        assignment={},
        steps=steps,
        engine="DPLL",
        explanation=(
            f"Formula «{text}» is UNSATISFIABLE (UNSAT).\n\n"
            "DPLL explored the search tree; every branch produced a conflict "
            "(empty clause), so no satisfying assignment exists."
        ),
    )


def dpll(
    clauses: list[set[str]],
    assignment: dict[str, bool],
    variables: list[str],
    steps: list[str] | None = None,
) -> tuple[bool, dict[str, bool]]:
    """Classic Davis–Putnam–Logemann–Loveland algorithm."""
    if steps is None:
        steps = []

    clauses = [set(c) for c in clauses]
    assignment = dict(assignment)

    # Unit propagation
    while True:
        unit = _find_unit(clauses)
        if unit is None:
            break
        var, val = _lit_to_assign(unit)
        steps.append(f"Unit propagate: {unit} ⇒ {var}={val}")
        assignment[var] = val
        clauses = _simplify(clauses, var, val)
        if any(len(c) == 0 for c in clauses):
            steps.append("Conflict: empty clause after unit propagation")
            return False, assignment
        if not clauses:
            steps.append("All clauses satisfied after unit propagation")
            return True, assignment

    # Pure literal elimination
    pure = _find_pure(clauses)
    while pure is not None:
        var, val = pure
        steps.append(f"Pure literal: {var}={val}")
        assignment[var] = val
        clauses = _simplify(clauses, var, val)
        if not clauses:
            return True, assignment
        pure = _find_pure(clauses)

    if not clauses:
        return True, assignment
    if any(len(c) == 0 for c in clauses):
        return False, assignment

    # Choose next unassigned variable
    remaining = [v for v in variables if v not in assignment]
    if not remaining:
        return True, assignment

    var = remaining[0]
    for val in (True, False):
        steps.append(f"Branch: try {var}={val}")
        new_clauses = _simplify(deepcopy(clauses), var, val)
        if any(len(c) == 0 for c in new_clauses):
            steps.append(f"Conflict on branch {var}={val}")
            continue
        sat, result = dpll(new_clauses, {**assignment, var: val}, variables, steps)
        if sat:
            return True, result

    steps.append(f"Both branches failed for {var}")
    return False, assignment


def _fmt(clause: set[str]) -> str:
    return "{" + ", ".join(sorted(clause)) + "}" if clause else "□"


def _lit_to_assign(lit: str) -> tuple[str, bool]:
    if lit.startswith("~"):
        return lit[1:], False
    return lit, True


def _find_unit(clauses: list[set[str]]) -> str | None:
    for c in clauses:
        if len(c) == 1:
            return next(iter(c))
    return None


def _find_pure(clauses: list[set[str]]) -> tuple[str, bool] | None:
    pos: set[str] = set()
    neg: set[str] = set()
    for c in clauses:
        for lit in c:
            if lit.startswith("~"):
                neg.add(lit[1:])
            else:
                pos.add(lit)
    for v in pos - neg:
        return v, True
    for v in neg - pos:
        return v, False
    return None


def _simplify(clauses: list[set[str]], var: str, val: bool) -> list[set[str]]:
    """Simplify clauses under var=val."""
    true_lit = var if val else f"~{var}"
    false_lit = f"~{var}" if val else var
    result: list[set[str]] = []
    for clause in clauses:
        if true_lit in clause:
            continue  # clause satisfied
        new_clause = set(clause)
        new_clause.discard(false_lit)
        result.append(new_clause)
    return result


def _solve_z3(text: str, ast: ASTNode) -> SATResult:
    try:
        import z3  # type: ignore
    except ImportError:
        result = _solve_dpll(text, ast)
        result.engine = "DPLL (Z3 unavailable)"
        result.steps.insert(0, "z3-solver not installed; fell back to DPLL")
        result.explanation += "\n\nNote: install z3-solver for the Z3 engine."
        return result

    cnf = convert_to_cnf(ast, include_dnf=False)
    clauses = to_clause_set(cnf.cnf_ast)
    solver = z3.Solver()
    bools: dict[str, z3.BoolRef] = {}

    def b(name: str) -> z3.BoolRef:
        if name not in bools:
            bools[name] = z3.Bool(name)
        return bools[name]

    for clause in clauses:
        lits = []
        for lit in clause:
            if lit.startswith("~"):
                lits.append(z3.Not(b(lit[1:])))
            else:
                lits.append(b(lit))
        solver.add(z3.Or(*lits) if lits else False)

    check = solver.check()
    if check == z3.sat:
        model = solver.model()
        assignment = {
            name: bool(model.evaluate(var, model_completion=True))
            for name, var in bools.items()
        }
        return SATResult(
            formula=text,
            satisfiable=True,
            status="SAT",
            assignment=assignment,
            steps=[f"Z3 result: sat", f"CNF: {cnf.cnf}"],
            engine="Z3",
            explanation=f"Z3 reports SAT for «{text}».\nAssignment: {assignment}",
        )

    return SATResult(
        formula=text,
        satisfiable=False,
        status="UNSAT",
        assignment={},
        steps=[f"Z3 result: unsat", f"CNF: {cnf.cnf}"],
        engine="Z3",
        explanation=f"Z3 reports UNSAT for «{text}».",
    )


def _solve_minisat(text: str, ast: ASTNode) -> SATResult:
    """Attempt MiniSAT via subprocess; fall back to DPLL."""
    import shutil
    import subprocess
    import tempfile
    from pathlib import Path

    if not shutil.which("minisat"):
        result = _solve_dpll(text, ast)
        result.engine = "DPLL (MiniSAT unavailable)"
        result.steps.insert(0, "minisat binary not found on PATH; fell back to DPLL")
        return result

    cnf = convert_to_cnf(ast, include_dnf=False)
    clauses = to_clause_set(cnf.cnf_ast)
    var_ids: dict[str, int] = {}
    next_id = 1
    dimacs_clauses: list[list[int]] = []
    for clause in clauses:
        nums: list[int] = []
        for lit in clause:
            neg = lit.startswith("~")
            name = lit[1:] if neg else lit
            if name not in var_ids:
                var_ids[name] = next_id
                next_id += 1
            nums.append(-var_ids[name] if neg else var_ids[name])
        dimacs_clauses.append(nums)

    with tempfile.TemporaryDirectory() as tmp:
        in_path = Path(tmp) / "in.cnf"
        out_path = Path(tmp) / "out.txt"
        lines = [f"p cnf {len(var_ids)} {len(dimacs_clauses)}"]
        for c in dimacs_clauses:
            lines.append(" ".join(str(x) for x in c) + " 0")
        in_path.write_text("\n".join(lines), encoding="utf-8")
        subprocess.run(
            ["minisat", str(in_path), str(out_path)],
            capture_output=True,
            check=False,
        )
        out = out_path.read_text(encoding="utf-8") if out_path.exists() else ""

    if "UNSAT" in out.upper():
        return SATResult(
            formula=text,
            satisfiable=False,
            status="UNSAT",
            assignment={},
            steps=["MiniSAT: UNSAT"],
            engine="MiniSAT",
            explanation=f"MiniSAT reports UNSAT for «{text}».",
        )

    # Parse SAT assignment if present
    assignment: dict[str, bool] = {}
    id_to_name = {v: k for k, v in var_ids.items()}
    for token in out.replace("\n", " ").split():
        if token in {"SAT", "UNSAT", "v"}:
            continue
        try:
            num = int(token)
        except ValueError:
            continue
        if num == 0:
            continue
        name = id_to_name.get(abs(num))
        if name:
            assignment[name] = num > 0

    return SATResult(
        formula=text,
        satisfiable=True,
        status="SAT",
        assignment=assignment,
        steps=["MiniSAT: SAT"],
        engine="MiniSAT",
        explanation=f"MiniSAT reports SAT for «{text}».\nAssignment: {assignment}",
    )
