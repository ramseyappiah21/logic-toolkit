# Testing Report

## Scope

Automated tests cover the parser, truth tables, equivalence, CNF, SAT (DPLL), resolution, predicate translation, proof assistant, SQLite history, reasoning engine, invalid inputs, and GUI smoke tests (pytest-qt, offscreen).

## How to run

```bash
pip install -r requirements.txt
pytest -v --tb=short
```

## Test inventory

| File | Focus |
|------|-------|
| `test_parser.py` | Lexer/parser, precedence, errors |
| `test_truth_table.py` | Classification, CSV, equivalence |
| `test_cnf_sat_resolution.py` | CNF steps, SAT/UNSAT, modus ponens |
| `test_predicate_proof.py` | FOL templates, proof methods |
| `test_database_engine.py` | SQLite + engine façade |
| `test_gui.py` | MainWindow + truth-table page |

## Expected outcomes

- Canonical equivalence: `P → Q` ≡ `¬P ∨ Q`
- Modus ponens via resolution: `{P→Q, P} ⊢ Q` is **Valid**
- `P ∧ ¬P` is UNSAT / contradiction
- Predicate examples from the brief translate correctly

## Manual UI checklist

- [ ] Dark / light theme toggle
- [ ] Sidebar navigation & shortcuts
- [ ] Live syntax error suggestions
- [ ] CSV / PDF export
- [ ] History search and clear
- [ ] Predicate edit-before-confirm flow

## Defects / limitations

- Predicate coverage is pattern-based (not full NLP).
- Natural deduction produces guided sketches validated by resolution.
- Z3 / MiniSAT require optional installs.
