"""Tests for truth tables and equivalence."""

from logic_toolkit.modules.equivalence import check_equivalence
from logic_toolkit.modules.truth_table import generate_truth_table, truth_table_to_csv


def test_tautology():
    r = generate_truth_table("P ∨ ¬P")
    assert r.classification == "tautology"
    assert all(r.results)


def test_contradiction():
    r = generate_truth_table("P ∧ ¬P")
    assert r.classification == "contradiction"
    assert not any(r.results)


def test_contingency():
    r = generate_truth_table("P ∧ Q")
    assert r.classification == "contingency"
    assert len(r.rows) == 4


def test_implication_table():
    r = generate_truth_table("P → Q")
    assert len(r.rows) == 4
    # Only F when P=T, Q=F
    false_rows = [row for row in r.rows if not row["result"]]
    assert len(false_rows) == 1
    assert false_rows[0]["P"] is True and false_rows[0]["Q"] is False


def test_csv_export():
    r = generate_truth_table("P ∨ Q")
    csv = truth_table_to_csv(r)
    assert "P" in csv and "Q" in csv
    assert "T" in csv


def test_equivalence_true():
    r = check_equivalence("P → Q", "¬P ∨ Q")
    assert r.equivalent


def test_equivalence_false():
    r = check_equivalence("P ∧ Q", "P ∨ Q")
    assert not r.equivalent
    assert r.differing_rows
