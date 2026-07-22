"""Logic reasoning modules."""

from .cnf import CNFResult, TransformationStep, convert_to_cnf, to_clause_set
from .equivalence import EquivalenceResult, check_equivalence
from .predicate import PredicateTranslation, translate_to_predicate
from .proof import ProofResult, generate_proof
from .resolution import ResolutionResult, prove_by_resolution
from .sat_solver import SATResult, solve_sat
from .truth_table import TruthTableResult, generate_truth_table, truth_table_to_csv

__all__ = [
    "CNFResult",
    "EquivalenceResult",
    "PredicateTranslation",
    "ProofResult",
    "ResolutionResult",
    "SATResult",
    "TransformationStep",
    "TruthTableResult",
    "check_equivalence",
    "convert_to_cnf",
    "generate_proof",
    "generate_truth_table",
    "prove_by_resolution",
    "solve_sat",
    "to_clause_set",
    "translate_to_predicate",
    "truth_table_to_csv",
]
