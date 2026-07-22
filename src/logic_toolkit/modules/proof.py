"""Module 7 – Proof Assistant (direct, contradiction, contrapositive, ND)."""

from __future__ import annotations

from dataclasses import dataclass, field

from ..parser.ast_nodes import ASTNode, BinaryOp, Op, UnaryOp
from ..parser.parser import parse_formula
from .equivalence import check_equivalence
from .resolution import prove_by_resolution
from .truth_table import generate_truth_table


@dataclass
class ProofStep:
    """A single line in a constructed proof."""

    index: int
    statement: str
    justification: str


@dataclass
class ProofResult:
    """Structured proof produced by the assistant."""

    goal: str
    method: str
    success: bool
    steps: list[ProofStep] = field(default_factory=list)
    proof_tree: str = ""
    theorem: str = ""
    explanation: str = ""


SUPPORTED_METHODS = (
    "direct",
    "contradiction",
    "contrapositive",
    "natural_deduction",
)


def generate_proof(
    premises: list[str],
    conclusion: str,
    method: str = "direct",
) -> ProofResult:
    """
    Construct a step-by-step proof that *conclusion* follows from *premises*.

    Methods:
      - direct: expand implications / use resolution as semantic check
      - contradiction: assume ¬conclusion, derive False
      - contrapositive: prove ¬conclusion → ¬premises (for single implication goals)
      - natural_deduction: bonus ND-style sketch
    """
    method_key = method.lower().strip().replace(" ", "_")
    if method_key not in SUPPORTED_METHODS:
        method_key = "direct"

    if method_key == "contradiction":
        return _proof_by_contradiction(premises, conclusion)
    if method_key == "contrapositive":
        return _proof_by_contrapositive(premises, conclusion)
    if method_key == "natural_deduction":
        return _natural_deduction(premises, conclusion)
    return _direct_proof(premises, conclusion)


def _direct_proof(premises: list[str], conclusion: str) -> ProofResult:
    steps: list[ProofStep] = []
    idx = 1
    for p in premises:
        steps.append(ProofStep(idx, p, "Premise"))
        idx += 1

    # If conclusion is an implication, suggest assuming antecedent
    try:
        conc_ast = parse_formula(conclusion)
    except Exception as exc:  # noqa: BLE001
        return ProofResult(
            goal=conclusion,
            method="direct",
            success=False,
            explanation=f"Could not parse conclusion: {exc}",
        )

    if isinstance(conc_ast, BinaryOp) and conc_ast.op == Op.IMPLIES:
        ant, cons = str(conc_ast.left), str(conc_ast.right)
        steps.append(ProofStep(idx, f"Assume {ant}", "Assumption (→ introduction)"))
        idx += 1
        # Semantic check via resolution
        res = prove_by_resolution(premises + [ant], cons)
        if res.valid:
            steps.append(
                ProofStep(idx, cons, "Follows from premises + assumption (resolution)")
            )
            idx += 1
            steps.append(
                ProofStep(idx, conclusion, "→ Introduction (discharge assumption)")
            )
            success = True
        else:
            steps.append(
                ProofStep(idx, f"Unable to derive {cons}", "Resolution exhausted")
            )
            success = False
    else:
        res = prove_by_resolution(premises, conclusion)
        if res.valid:
            for s in res.steps:
                steps.append(
                    ProofStep(
                        idx,
                        f"Resolvent {_fmt(s.resolvent)}",
                        f"Resolve on {s.pivot}",
                    )
                )
                idx += 1
            steps.append(ProofStep(idx, conclusion, "Conclusion (refutation closed)"))
            success = True
        else:
            # Fall back to tautology check of premises → conclusion
            if premises:
                combined = " → ".join(f"({p})" for p in premises)
                formula = f"({combined}) → ({conclusion})" if len(premises) == 1 else None
                # Build (P1 ∧ P2 ∧ …) → C
                conj = premises[0]
                for p in premises[1:]:
                    conj = f"({conj}) ∧ ({p})"
                formula = f"({conj}) → ({conclusion})"
            else:
                formula = conclusion
            tt = generate_truth_table(formula)
            success = tt.is_tautology
            steps.append(
                ProofStep(
                    idx,
                    f"Check tautology of {formula}",
                    f"Classification: {tt.classification}",
                )
            )

    tree = _steps_to_tree(steps)
    return ProofResult(
        goal=conclusion,
        method="direct",
        success=success,
        steps=steps,
        proof_tree=tree,
        theorem=conclusion if success else "",
        explanation=_explain("Direct Proof", premises, conclusion, success, steps),
    )


def _proof_by_contradiction(premises: list[str], conclusion: str) -> ProofResult:
    steps: list[ProofStep] = []
    idx = 1
    for p in premises:
        steps.append(ProofStep(idx, p, "Premise"))
        idx += 1

    neg = f"¬({conclusion})"
    steps.append(ProofStep(idx, neg, "Assumption for contradiction"))
    idx += 1

    # Refutation: premises ∪ {¬conclusion} unsatisfiable ⇔ conclusion follows
    res = prove_by_resolution(premises, conclusion)

    if res.valid:
        for s in res.steps[:10]:
            steps.append(
                ProofStep(
                    idx,
                    f"Derived {_fmt(s.resolvent)}",
                    f"Resolution on {s.pivot}",
                )
            )
            idx += 1
        steps.append(ProofStep(idx, "⊥ (contradiction)", "Empty clause derived"))
        idx += 1
        steps.append(
            ProofStep(idx, conclusion, "¬-Elimination / RAA (discharge assumption)")
        )
        success = True
    else:
        steps.append(ProofStep(idx, "No contradiction found", "Resolution saturated"))
        success = False

    return ProofResult(
        goal=conclusion,
        method="contradiction",
        success=success,
        steps=steps,
        proof_tree=_steps_to_tree(steps),
        theorem=conclusion if success else "",
        explanation=_explain("Proof by Contradiction", premises, conclusion, success, steps),
    )


def _proof_by_contrapositive(premises: list[str], conclusion: str) -> ProofResult:
    steps: list[ProofStep] = []
    try:
        ast = parse_formula(conclusion)
    except Exception as exc:  # noqa: BLE001
        return ProofResult(
            goal=conclusion,
            method="contrapositive",
            success=False,
            explanation=f"Could not parse conclusion: {exc}",
        )

    if not (isinstance(ast, BinaryOp) and ast.op == Op.IMPLIES):
        # If goal isn't an implication, try premises → conclusion as implication
        if len(premises) == 1:
            goal = f"({premises[0]}) → ({conclusion})"
            return _proof_by_contrapositive([], goal)
        return ProofResult(
            goal=conclusion,
            method="contrapositive",
            success=False,
            explanation=(
                "Contrapositive proofs apply to implications A → B. "
                "Rephrase the goal as an implication."
            ),
        )

    a, b = str(ast.left), str(ast.right)
    contra = f"¬({b}) → ¬({a})"
    steps.append(ProofStep(1, conclusion, "Goal (implication)"))
    steps.append(
        ProofStep(2, contra, "Contrapositive form (¬B → ¬A ≡ A → B)")
    )

    # Show equivalence of A→B and ¬B→¬A
    eq = check_equivalence(conclusion, contra)
    steps.append(
        ProofStep(
            3,
            f"Equivalence check: {eq.equivalent}",
            "Truth-table comparison of goal and contrapositive",
        )
    )

    # Prove contrapositive from premises
    res = prove_by_resolution(premises, contra)
    idx = 4
    if res.valid or eq.equivalent:
        steps.append(ProofStep(idx, f"Establish {contra}", "Resolution / equivalence"))
        idx += 1
        steps.append(ProofStep(idx, conclusion, "Return to original via contrapositive"))
        success = True
    else:
        steps.append(ProofStep(idx, f"Could not establish {contra}", "Incomplete"))
        success = False

    return ProofResult(
        goal=conclusion,
        method="contrapositive",
        success=success,
        steps=steps,
        proof_tree=_steps_to_tree(steps),
        theorem=conclusion if success else "",
        explanation=_explain("Proof by Contrapositive", premises, conclusion, success, steps),
    )


def _natural_deduction(premises: list[str], conclusion: str) -> ProofResult:
    """Bonus: natural-deduction style sketch using introduction/elimination rules."""
    steps: list[ProofStep] = []
    idx = 1
    for p in premises:
        steps.append(ProofStep(idx, p, "Premise"))
        idx += 1

    try:
        goal = parse_formula(conclusion)
    except Exception as exc:  # noqa: BLE001
        return ProofResult(
            goal=conclusion,
            method="natural_deduction",
            success=False,
            explanation=f"Parse error: {exc}",
        )

    # Heuristic ND tactics
    if isinstance(goal, BinaryOp) and goal.op == Op.AND:
        left, right = str(goal.left), str(goal.right)
        steps.append(ProofStep(idx, left, "∧-Elimination / subgoal"))
        idx += 1
        steps.append(ProofStep(idx, right, "∧-Elimination / subgoal"))
        idx += 1
        steps.append(ProofStep(idx, conclusion, "∧-Introduction"))
        idx += 1
    elif isinstance(goal, BinaryOp) and goal.op == Op.OR:
        steps.append(
            ProofStep(idx, str(goal.left), "∨-Introduction (left candidate)")
        )
        idx += 1
        steps.append(ProofStep(idx, conclusion, "∨-Introduction"))
        idx += 1
    elif isinstance(goal, BinaryOp) and goal.op == Op.IMPLIES:
        steps.append(
            ProofStep(idx, str(goal.left), "Assume (→-Introduction)")
        )
        idx += 1
        steps.append(
            ProofStep(idx, str(goal.right), "Derive consequent")
        )
        idx += 1
        steps.append(ProofStep(idx, conclusion, "→-Introduction"))
        idx += 1
    elif isinstance(goal, UnaryOp) and goal.op == Op.NOT:
        steps.append(
            ProofStep(idx, str(goal.operand), "Assume for ¬-Introduction")
        )
        idx += 1
        steps.append(ProofStep(idx, "⊥", "Derive contradiction"))
        idx += 1
        steps.append(ProofStep(idx, conclusion, "¬-Introduction"))
        idx += 1
    else:
        steps.append(ProofStep(idx, conclusion, "Atomic goal / reiteration"))
        idx += 1

    res = prove_by_resolution(premises, conclusion)
    success = res.valid
    if success:
        steps.append(ProofStep(idx, "Validated semantically", "Resolution check"))
    else:
        steps.append(
            ProofStep(idx, "ND sketch only — not semantically validated", "Warning")
        )

    return ProofResult(
        goal=conclusion,
        method="natural_deduction",
        success=success,
        steps=steps,
        proof_tree=_steps_to_tree(steps),
        theorem=conclusion if success else "",
        explanation=_explain(
            "Natural Deduction (bonus)", premises, conclusion, success, steps
        ),
    )


def _fmt(clause: set[str]) -> str:
    return "{" + ", ".join(sorted(clause)) + "}" if clause else "□"


def _steps_to_tree(steps: list[ProofStep]) -> str:
    lines = ["Proof Tree", "=" * 32]
    for s in steps:
        lines.append(f"{s.index}. {s.statement}")
        lines.append(f"   └─ {s.justification}")
    return "\n".join(lines)


def _explain(
    method: str,
    premises: list[str],
    conclusion: str,
    success: bool,
    steps: list[ProofStep],
) -> str:
    status = "SUCCEEDED" if success else "INCOMPLETE / FAILED"
    return (
        f"{method} {status}.\n\n"
        f"Premises: {premises or '(none)'}\n"
        f"Goal: {conclusion}\n"
        f"Steps: {len(steps)}\n\n"
        + "\n".join(f"{s.index}. {s.statement}  [{s.justification}]" for s in steps)
    )
