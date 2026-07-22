# User Manual

## Starting the application

Run `python main.py`. The dashboard lists all modules. Use the left sidebar or `Ctrl+1…8` to navigate.

## Module guides

### 1. Truth Table Generator

1. Enter a formula, e.g. `(P → Q) ∧ P`.
2. Watch live validation under the editor.
3. Click **Generate Truth Table** (or `Ctrl+Enter`).
4. Read the classification badge (tautology / contradiction / contingency).
5. Export via **Export CSV** or **Export PDF**.

### 2. Equivalence Checker

1. Enter Formula A and Formula B.
2. Click **Check Equivalence**.
3. If not equivalent, the explanation shows the first counter-example assignment.

### 3. CNF Converter

1. Enter a formula.
2. Click **Convert**.
3. Inspect the step tree (eliminate ↔, eliminate →, NNF, distribute).
4. Read CNF and DNF results.

### 4. Resolution Prover

1. Enter premises, one per line.
2. Enter the conclusion.
3. Click **Prove**. Status is Valid, Invalid, or Unsatisfiable.
4. Expand the derivation trace for each resolvent.

### 5. SAT Solver

1. Enter a propositional formula.
2. Choose engine: DPLL (default), Z3, or MiniSAT.
3. View SAT/UNSAT and variable assignments.

### 6. Predicate Translator

1. Type an English sentence (e.g. *Every student passed Logic.*).
2. Click **Translate**, edit the FOL formula if needed.
3. Click **Confirm** to save to history.

### 7. Proof Assistant

1. Enter premises and a goal.
2. Select method: Direct, Contradiction, Contrapositive, or Natural Deduction.
3. Review the step list and proof tree.

### History, Settings, Help

- **History** — search and replay past work.
- **Settings** — theme, animations, auto-save.
- **Help** — operators and shortcuts.
- Top search bar jumps to modules or searches history.

## Tips

- Prefer Unicode operators from the Help panel, or ASCII equivalents.
- Copy/paste works in every editor.
- Invalid syntax is highlighted with a suggested fix.
