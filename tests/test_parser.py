"""Tests for the recursive-descent parser."""

import pytest

from logic_toolkit.parser import ParseError, parse_formula, validate_formula
from logic_toolkit.parser.ast_nodes import BinaryOp, Op, UnaryOp, Var, evaluate


def test_parse_simple_var():
    ast = parse_formula("P")
    assert isinstance(ast, Var)
    assert ast.name == "P"


def test_parse_implication():
    ast = parse_formula("P → Q")
    assert isinstance(ast, BinaryOp)
    assert ast.op == Op.IMPLIES


def test_parse_ascii_operators():
    ast = parse_formula("(P -> Q) & ~R")
    assert "P" in ast.variables()
    assert "Q" in ast.variables()
    assert "R" in ast.variables()


def test_parse_xor_and_iff():
    ast = parse_formula("P xor Q <-> R")
    assert isinstance(ast, BinaryOp)


def test_right_associative_implies():
    ast = parse_formula("P → Q → R")
    assert isinstance(ast, BinaryOp)
    assert isinstance(ast.right, BinaryOp)
    assert ast.right.op == Op.IMPLIES


def test_negation():
    ast = parse_formula("¬¬P")
    assert evaluate(ast, {"P": True}) is True
    assert evaluate(ast, {"P": False}) is False


def test_precedence():
    # P ∨ Q ∧ R  ≡  P ∨ (Q ∧ R)
    ast = parse_formula("P ∨ Q ∧ R")
    assert evaluate(ast, {"P": False, "Q": True, "R": False}) is False
    assert evaluate(ast, {"P": False, "Q": True, "R": True}) is True


def test_unbalanced_paren():
    with pytest.raises(ParseError):
        parse_formula("(P ∧ Q")


def test_empty():
    with pytest.raises(ParseError):
        parse_formula("   ")


def test_validate_ok():
    result = validate_formula("P ∧ Q")
    assert result.ok
    assert result.variables == ["P", "Q"]


def test_validate_bad():
    result = validate_formula("P ∧")
    assert not result.ok
    assert result.suggestion
