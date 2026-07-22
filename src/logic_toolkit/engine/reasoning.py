"""Central reasoning engine – facade over all logic modules."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from ..modules.cnf import convert_to_cnf
from ..modules.equivalence import check_equivalence
from ..modules.predicate import translate_to_predicate
from ..modules.proof import generate_proof
from ..modules.resolution import prove_by_resolution
from ..modules.sat_solver import solve_sat
from ..modules.truth_table import generate_truth_table
from ..parser.validator import validate_formula


@dataclass
class EngineResponse:
    ok: bool
    module: str
    data: Any
    message: str = ""


class ReasoningEngine:
    """MVC Model-layer facade used by GUI controllers."""

    def validate(self, formula: str) -> EngineResponse:
        result = validate_formula(formula)
        return EngineResponse(
            ok=result.ok,
            module="validator",
            data=result,
            message=result.error or "OK",
        )

    def truth_table(self, formula: str) -> EngineResponse:
        try:
            data = generate_truth_table(formula)
            return EngineResponse(True, "truth_table", data, data.explanation)
        except Exception as exc:  # noqa: BLE001
            return EngineResponse(False, "truth_table", None, str(exc))

    def equivalence(self, a: str, b: str) -> EngineResponse:
        try:
            data = check_equivalence(a, b)
            return EngineResponse(True, "equivalence", data, data.explanation)
        except Exception as exc:  # noqa: BLE001
            return EngineResponse(False, "equivalence", None, str(exc))

    def cnf(self, formula: str) -> EngineResponse:
        try:
            data = convert_to_cnf(formula)
            return EngineResponse(True, "cnf", data, data.explanation)
        except Exception as exc:  # noqa: BLE001
            return EngineResponse(False, "cnf", None, str(exc))

    def resolution(self, premises: list[str], conclusion: str) -> EngineResponse:
        try:
            data = prove_by_resolution(premises, conclusion)
            return EngineResponse(True, "resolution", data, data.explanation)
        except Exception as exc:  # noqa: BLE001
            return EngineResponse(False, "resolution", None, str(exc))

    def sat(self, formula: str, engine: str = "DPLL") -> EngineResponse:
        try:
            data = solve_sat(formula, engine=engine)
            return EngineResponse(True, "sat", data, data.explanation)
        except Exception as exc:  # noqa: BLE001
            return EngineResponse(False, "sat", None, str(exc))

    def predicate(self, english: str) -> EngineResponse:
        try:
            data = translate_to_predicate(english)
            return EngineResponse(True, "predicate", data, data.explanation)
        except Exception as exc:  # noqa: BLE001
            return EngineResponse(False, "predicate", None, str(exc))

    def proof(
        self,
        premises: list[str],
        conclusion: str,
        method: str = "direct",
    ) -> EngineResponse:
        try:
            data = generate_proof(premises, conclusion, method=method)
            return EngineResponse(True, "proof", data, data.explanation)
        except Exception as exc:  # noqa: BLE001
            return EngineResponse(False, "proof", None, str(exc))
