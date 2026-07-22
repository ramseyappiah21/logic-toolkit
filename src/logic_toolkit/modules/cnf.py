"""Module 3 – CNF / DNF Converter with step-by-step transformations."""

from __future__ import annotations

from dataclasses import dataclass, field

from ..parser.ast_nodes import ASTNode, BinaryOp, Op, UnaryOp, Var
from ..parser.parser import parse_formula


@dataclass
class TransformationStep:
    """One rewrite step in the normalisation pipeline."""

    description: str
    before: str
    after: str


@dataclass
class CNFResult:
    """Result of converting a formula to CNF (and optionally DNF)."""

    original: str
    cnf: str
    dnf: str
    cnf_ast: ASTNode
    dnf_ast: ASTNode
    steps: list[TransformationStep] = field(default_factory=list)
    explanation: str = ""


def _eq(a: ASTNode, b: ASTNode) -> bool:
    return str(a) == str(b)


def convert_to_cnf(formula: str | ASTNode, include_dnf: bool = True) -> CNFResult:
    """Convert *formula* to CNF, recording every transformation step."""
    if isinstance(formula, str):
        original_text = formula
        ast = parse_formula(formula)
    else:
        ast = formula
        original_text = str(ast)

    steps: list[TransformationStep] = []
    current = ast.copy()

    def record(desc: str, before: ASTNode, after: ASTNode) -> ASTNode:
        if not _eq(before, after):
            steps.append(
                TransformationStep(desc, str(before), str(after))
            )
        return after

    # 1. Eliminate ↔
    nxt = _elim_iff(current)
    current = record("Eliminate biconditionals (A ↔ B ≡ (A→B) ∧ (B→A))", current, nxt)

    # 2. Eliminate →
    nxt = _elim_implies(current)
    current = record("Eliminate implications (A → B ≡ ¬A ∨ B)", current, nxt)

    # 3. Push negations (De Morgan + double negation)
    nxt = _nnf(current)
    current = record("Negation normal form (De Morgan, ¬¬A ≡ A)", current, nxt)

    # 4. Distribute ∨ over ∧ for CNF
    cnf_ast = _distribute_or_over_and(current)
    cnf_ast = record("Distribute ∨ over ∧ to obtain CNF", current, cnf_ast)

    dnf_ast = cnf_ast
    if include_dnf:
        # Recompute NNF then distribute ∧ over ∨
        base = _nnf(_elim_implies(_elim_iff(ast.copy())))
        dnf_ast = _distribute_and_over_or(base)
        if not _eq(base, dnf_ast):
            steps.append(
                TransformationStep(
                    "Distribute ∧ over ∨ to obtain DNF (bonus)",
                    str(base),
                    str(dnf_ast),
                )
            )

    explanation = (
        f"Converted «{original_text}» to Conjunctive Normal Form (CNF).\n"
        f"CNF: {cnf_ast}\n"
        f"DNF: {dnf_ast}\n\n"
        "Pipeline: eliminate ↔ → eliminate → → NNF → distribute."
    )

    return CNFResult(
        original=original_text,
        cnf=str(cnf_ast),
        dnf=str(dnf_ast),
        cnf_ast=cnf_ast,
        dnf_ast=dnf_ast,
        steps=steps,
        explanation=explanation,
    )


# ---------------------------------------------------------------------------
# Rewrite helpers
# ---------------------------------------------------------------------------

def _elim_iff(node: ASTNode) -> ASTNode:
    if isinstance(node, Var):
        return node.copy()
    if isinstance(node, UnaryOp):
        return UnaryOp(node.op, _elim_iff(node.operand))
    assert isinstance(node, BinaryOp)
    left = _elim_iff(node.left)
    right = _elim_iff(node.right)
    if node.op == Op.IFF:
        # (A→B) ∧ (B→A)
        return BinaryOp(
            Op.AND,
            BinaryOp(Op.IMPLIES, left, right),
            BinaryOp(Op.IMPLIES, right.copy(), left.copy()),
        )
    return BinaryOp(node.op, left, right)


def _elim_implies(node: ASTNode) -> ASTNode:
    if isinstance(node, Var):
        return node.copy()
    if isinstance(node, UnaryOp):
        return UnaryOp(node.op, _elim_implies(node.operand))
    assert isinstance(node, BinaryOp)
    left = _elim_implies(node.left)
    right = _elim_implies(node.right)
    if node.op == Op.IMPLIES:
        return BinaryOp(Op.OR, UnaryOp(Op.NOT, left), right)
    if node.op == Op.XOR:
        # A⊕B ≡ (A∨B) ∧ ¬(A∧B)
        return BinaryOp(
            Op.AND,
            BinaryOp(Op.OR, left, right),
            UnaryOp(Op.NOT, BinaryOp(Op.AND, left.copy(), right.copy())),
        )
    return BinaryOp(node.op, left, right)


def _nnf(node: ASTNode) -> ASTNode:
    """Convert to negation normal form."""
    if isinstance(node, Var):
        return node.copy()
    if isinstance(node, UnaryOp) and node.op == Op.NOT:
        inner = node.operand
        if isinstance(inner, Var):
            return UnaryOp(Op.NOT, inner.copy())
        if isinstance(inner, UnaryOp) and inner.op == Op.NOT:
            return _nnf(inner.operand)  # ¬¬A ≡ A
        if isinstance(inner, BinaryOp):
            if inner.op == Op.AND:
                # ¬(A∧B) ≡ ¬A ∨ ¬B
                return BinaryOp(
                    Op.OR,
                    _nnf(UnaryOp(Op.NOT, inner.left)),
                    _nnf(UnaryOp(Op.NOT, inner.right)),
                )
            if inner.op == Op.OR:
                # ¬(A∨B) ≡ ¬A ∧ ¬B
                return BinaryOp(
                    Op.AND,
                    _nnf(UnaryOp(Op.NOT, inner.left)),
                    _nnf(UnaryOp(Op.NOT, inner.right)),
                )
        return UnaryOp(Op.NOT, _nnf(inner))
    if isinstance(node, UnaryOp):
        return UnaryOp(node.op, _nnf(node.operand))
    assert isinstance(node, BinaryOp)
    return BinaryOp(node.op, _nnf(node.left), _nnf(node.right))


def _distribute_or_over_and(node: ASTNode) -> ASTNode:
    """Push disjunctions inward until CNF shape is reached."""
    if isinstance(node, (Var, UnaryOp)):
        if isinstance(node, UnaryOp):
            return UnaryOp(node.op, _distribute_or_over_and(node.operand))
        return node.copy()
    assert isinstance(node, BinaryOp)
    left = _distribute_or_over_and(node.left)
    right = _distribute_or_over_and(node.right)
    if node.op == Op.AND:
        return BinaryOp(Op.AND, left, right)
    if node.op == Op.OR:
        # (A∧B) ∨ C  ≡  (A∨C) ∧ (B∨C)
        if isinstance(left, BinaryOp) and left.op == Op.AND:
            return _distribute_or_over_and(
                BinaryOp(
                    Op.AND,
                    BinaryOp(Op.OR, left.left, right),
                    BinaryOp(Op.OR, left.right, right.copy()),
                )
            )
        if isinstance(right, BinaryOp) and right.op == Op.AND:
            return _distribute_or_over_and(
                BinaryOp(
                    Op.AND,
                    BinaryOp(Op.OR, left, right.left),
                    BinaryOp(Op.OR, left.copy(), right.right),
                )
            )
        return BinaryOp(Op.OR, left, right)
    return BinaryOp(node.op, left, right)


def _distribute_and_over_or(node: ASTNode) -> ASTNode:
    """Push conjunctions inward until DNF shape is reached."""
    if isinstance(node, (Var, UnaryOp)):
        if isinstance(node, UnaryOp):
            return UnaryOp(node.op, _distribute_and_over_or(node.operand))
        return node.copy()
    assert isinstance(node, BinaryOp)
    left = _distribute_and_over_or(node.left)
    right = _distribute_and_over_or(node.right)
    if node.op == Op.OR:
        return BinaryOp(Op.OR, left, right)
    if node.op == Op.AND:
        if isinstance(left, BinaryOp) and left.op == Op.OR:
            return _distribute_and_over_or(
                BinaryOp(
                    Op.OR,
                    BinaryOp(Op.AND, left.left, right),
                    BinaryOp(Op.AND, left.right, right.copy()),
                )
            )
        if isinstance(right, BinaryOp) and right.op == Op.OR:
            return _distribute_and_over_or(
                BinaryOp(
                    Op.OR,
                    BinaryOp(Op.AND, left, right.left),
                    BinaryOp(Op.AND, left.copy(), right.right),
                )
            )
        return BinaryOp(Op.AND, left, right)
    return BinaryOp(node.op, left, right)


def to_clause_set(cnf_ast: ASTNode) -> list[set[str]]:
    """
    Flatten a CNF AST into a list of clauses.

    Each clause is a set of literals encoded as 'P' or '~P'.
    """
    conjuncts = _split(cnf_ast, Op.AND)
    clauses: list[set[str]] = []
    for conj in conjuncts:
        lits = _split(conj, Op.OR)
        clause: set[str] = set()
        for lit in lits:
            clause.add(_literal_str(lit))
        clauses.append(clause)
    return clauses


def _split(node: ASTNode, op: Op) -> list[ASTNode]:
    if isinstance(node, BinaryOp) and node.op == op:
        return _split(node.left, op) + _split(node.right, op)
    return [node]


def _literal_str(node: ASTNode) -> str:
    if isinstance(node, Var):
        return node.name
    if isinstance(node, UnaryOp) and node.op == Op.NOT and isinstance(node.operand, Var):
        return f"~{node.operand.name}"
    # Fallback for unexpected non-literal
    return str(node)
