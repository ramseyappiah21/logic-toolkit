"""Tests for database and invalid inputs."""

from logic_toolkit.database.history import HistoryDatabase
from logic_toolkit.engine.reasoning import ReasoningEngine
from logic_toolkit.parser import validate_formula


def test_history_roundtrip(tmp_path):
    db = HistoryDatabase(tmp_path / "test.db")
    hid = db.add_history("truth_table", "P ∨ Q", "contingency")
    assert hid > 0
    entries = db.list_history()
    assert entries[0].input_text == "P ∨ Q"
    found = db.search_history("contingency")
    assert found
    db.set_setting("theme", "dark")
    assert db.get_setting("theme") == "dark"
    db.add_recent_file("/tmp/demo.txt")
    assert db.list_recent_files()


def test_engine_invalid():
    eng = ReasoningEngine()
    resp = eng.truth_table("P ∧")
    assert not resp.ok


def test_invalid_chars():
    r = validate_formula("P # Q")
    assert not r.ok


def test_engine_modules_smoke():
    eng = ReasoningEngine()
    assert eng.validate("P ∧ Q").ok
    assert eng.truth_table("P").ok
    assert eng.equivalence("P", "P").ok
    assert eng.cnf("P → Q").ok
    assert eng.resolution(["P"], "P").ok
    assert eng.sat("P ∨ ¬P").ok
    assert eng.predicate("Every bird flies.").ok
    assert eng.proof(["P"], "P", "direct").ok
