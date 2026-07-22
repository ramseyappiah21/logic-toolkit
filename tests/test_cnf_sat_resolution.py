"""Tests for CNF conversion, SAT, and resolution."""

from logic_toolkit.modules.cnf import convert_to_cnf, to_clause_set
from logic_toolkit.modules.resolution import prove_by_resolution
from logic_toolkit.modules.sat_solver import solve_sat


def test_cnf_implication():
    r = convert_to_cnf("P → Q")
    assert "¬P" in r.cnf or "~P" in r.cnf.replace("¬", "~") or "∨" in r.cnf
    # Should be equivalent to ¬P ∨ Q
    assert "P" in r.cnf and "Q" in r.cnf
    assert r.steps  # at least implication elimination


def test_cnf_iff():
    r = convert_to_cnf("P ↔ Q")
    assert "∧" in r.cnf
    assert r.dnf


def test_clause_set():
    r = convert_to_cnf("(P ∨ Q) ∧ (¬P ∨ R)")
    clauses = to_clause_set(r.cnf_ast)
    assert len(clauses) >= 2


def test_sat_satisfiable():
    r = solve_sat("(P ∨ Q) ∧ ¬P")
    assert r.satisfiable
    assert r.status == "SAT"
    assert r.assignment.get("P") is False
    assert r.assignment.get("Q") is True


def test_sat_unsat():
    r = solve_sat("P ∧ ¬P")
    assert not r.satisfiable
    assert r.status == "UNSAT"


def test_resolution_modus_ponens():
    r = prove_by_resolution(["P → Q", "P"], "Q")
    assert r.valid
    assert r.status == "Valid"


def test_resolution_invalid():
    r = prove_by_resolution(["P"], "Q")
    assert not r.valid
    assert r.status == "Invalid"
