"""Tests for predicate translation and proof assistant."""

from logic_toolkit.modules.predicate import translate_to_predicate
from logic_toolkit.modules.proof import generate_proof


def test_every_student():
    r = translate_to_predicate("Every student passed Logic.")
    assert "∀x" in r.formula
    assert "Student" in r.formula
    assert "Passed" in r.formula


def test_john_likes_books():
    r = translate_to_predicate("John likes every book.")
    assert "∀x" in r.formula
    assert "Book" in r.formula
    assert "Likes" in r.formula


def test_some_student():
    r = translate_to_predicate("Some student passed.")
    assert "∃x" in r.formula


def test_editable_formula():
    r = translate_to_predicate("Every cat sleeps.")
    assert r.editable
    assert r.formula


def test_direct_proof_modus_ponens():
    r = generate_proof(["P → Q", "P"], "Q", method="direct")
    assert r.success
    assert r.steps


def test_contradiction_proof():
    r = generate_proof(["P → Q", "P"], "Q", method="contradiction")
    assert r.success


def test_contrapositive_on_implication():
    r = generate_proof([], "P → P", method="contrapositive")
    assert r.success or r.steps  # tautological implication
