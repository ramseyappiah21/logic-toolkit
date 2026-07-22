# Technical Documentation

## System overview

The toolkit is a Python desktop application organised as **Model–View–Controller**:

| Layer | Responsibility | Location |
|-------|----------------|----------|
| View | PySide6 pages, themes, widgets | `gui/` |
| Controller | `MainWindow` navigation, history hooks | `gui/main_window.py` |
| Model | Parser, modules, engine, SQLite | `parser/`, `modules/`, `engine/`, `database/` |

## Data flow

1. User enters text in a page widget.
2. `ExpressionEditor` live-validates via `validate_formula`.
3. On run, the page calls `ReasoningEngine.<module>(...)`.
4. The engine invokes the corresponding module (truth table, CNF, …).
5. Results are rendered in tables / text panes and optionally persisted.

## Parser pipeline

```
Source text → Lexer (tokens) → Recursive Descent Parser → AST
```

AST node types: `Var`, `UnaryOp`, `BinaryOp`. Evaluation uses the visitor pattern (`EvalVisitor`).

## Persistence

SQLite schema (`database/logic_toolkit.db`):

- `history(id, module, input_text, output_text, created_at, meta_json)`
- `settings(key, value)`
- `recent_files(id, path, opened_at)`

## Extensibility

- Add a module under `modules/`, expose it on `ReasoningEngine`, add a GUI page, register in `MainWindow`.
- New operators: extend `lexer.py` token maps and `parser.py` productions.

## Dependencies

| Package | Role |
|---------|------|
| PySide6 | GUI |
| sympy | Available for symbolic experiments (core algorithms are custom) |
| nltk | Optional English tokenisation |
| graphviz | Optional proof-tree rendering |
| reportlab | PDF export |
| pytest / pytest-qt | Testing |
