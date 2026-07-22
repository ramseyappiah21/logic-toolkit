# API Documentation

## Parser

### `parse_formula(text: str) -> ASTNode`
Parse a propositional formula. Raises `ParseError`.

### `validate_formula(text: str) -> ValidationResult`
Non-throwing validation with error position and suggestion.

### `evaluate(node: ASTNode, assignment: dict[str, bool]) -> bool`
Evaluate an AST under a truth assignment.

## Modules

### `generate_truth_table(formula) -> TruthTableResult`
### `check_equivalence(a, b) -> EquivalenceResult`
### `convert_to_cnf(formula, include_dnf=True) -> CNFResult`
### `prove_by_resolution(premises, conclusion) -> ResolutionResult`
### `solve_sat(formula, engine="DPLL") -> SATResult`
### `translate_to_predicate(english) -> PredicateTranslation`
### `generate_proof(premises, conclusion, method="direct") -> ProofResult`

## Engine

### `ReasoningEngine`
Facade returning `EngineResponse(ok, module, data, message)` for each feature.

## Database

### `HistoryDatabase`
- `add_history(module, input_text, output_text, meta=None)`
- `list_history(limit=100, module=None)`
- `search_history(query)`
- `get_setting` / `set_setting`
- `add_recent_file` / `list_recent_files`

## Export

### `export_csv(result, path)` / `truth_table_pdf(result, path)` / `export_text(content, path)`
