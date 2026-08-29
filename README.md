# Intelligent Logic Verification and Automated Reasoning Toolkit

A modern desktop application for propositional and predicate logic — truth tables, equivalence checking, CNF/DNF conversion, resolution proofs, SAT solving, English→FOL translation, and an interactive proof assistant.

Built for **UMaT CE 474 – Logic of Computer Science (Group Project 2)** quality expectations.

![Python](https://img.shields.io/badge/Python-3.12%2B-blue)
![PySide6](https://img.shields.io/badge/GUI-PySide6-green)
![License](https://img.shields.io/badge/License-MIT-lightgrey)

---

## Features

| Module | Capability |
|--------|------------|
| **Truth Table Generator** | Full tables, tautology/contradiction/contingency, CSV & PDF export |
| **Equivalence Checker** | Side-by-side comparison with counter-examples |
| **CNF Converter** | Step-by-step CNF + DNF transformations |
| **Resolution Prover** | Refutation proofs with derivation traces |
| **SAT Solver** | DPLL (optional Z3 / MiniSAT) |
| **Predicate Translator** | English → first-order logic (editable) |
| **Proof Assistant** | Direct, contradiction, contrapositive, natural deduction |
| **Modern GUI** | VS Code–style desktop UI + browser website, dark theme, history, shortcuts |

## Architecture (MVC)

```
GUI  →  Input Parser  →  Syntax Validator  →  AST
     →  Reasoning Engine  →  Logic Modules  →  Output Formatter  →  GUI
```

## Quick Start

```bash
# 1. Create a virtual environment
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate

# 2. Install dependencies
# Web / shared:
pip install -r requirements.txt
# Desktop GUI extras:
pip install -r requirements-desktop.txt

# 3a. Desktop app (PySide6)
python main.py

# 3b. Website (browser) — http://127.0.0.1:8000
python run_web.py

# 4. Run tests
pytest -v
```

See [docs/WEBSITE.md](docs/WEBSITE.md) for the web UI, REST API, and **Vercel deploy**.

## Project Structure

```
logic-toolkit/
├── main.py
├── requirements.txt
├── pytest.ini
├── README.md
├── src/logic_toolkit/
│   ├── parser/          # Lexer, recursive-descent parser, AST
│   ├── modules/         # Eight functional modules
│   ├── engine/          # Reasoning facade
│   ├── database/        # SQLite history
│   ├── utils/           # Export + proof trees
│   └── gui/             # PySide6 MVC views
├── tests/
├── docs/
├── assets/
└── database/
```

## Documentation

| Document | Path |
|----------|------|
| Installation Guide | [docs/INSTALLATION.md](docs/INSTALLATION.md) |
| Website Guide | [docs/WEBSITE.md](docs/WEBSITE.md) |
| User Manual | [docs/USER_MANUAL.md](docs/USER_MANUAL.md) |
| Technical Documentation | [docs/TECHNICAL.md](docs/TECHNICAL.md) |
| Algorithm Documentation | [docs/ALGORITHMS.md](docs/ALGORITHMS.md) |
| Developer Guide | [docs/DEVELOPER.md](docs/DEVELOPER.md) |
| API Documentation | [docs/API.md](docs/API.md) |
| Testing Report | [docs/TESTING_REPORT.md](docs/TESTING_REPORT.md) |
| Presentation Outline | [docs/PRESENTATION_OUTLINE.md](docs/PRESENTATION_OUTLINE.md) |
| Technical Report Outline | [docs/TECHNICAL_REPORT_OUTLINE.md](docs/TECHNICAL_REPORT_OUTLINE.md) |

## Supported Operators

| Logic | Symbols | ASCII |
|-------|---------|-------|
| NOT | ¬ | `~` `!` `not` |
| AND | ∧ | `&` `and` |
| OR | ∨ | `\|` `or` |
| XOR | ⊕ | `^` `xor` |
| Implies | → | `->` `=>` |
| Iff | ↔ | `<->` `<=>` |

## Keyboard Shortcuts

- `Ctrl+Enter` — Run current tool  
- `Ctrl+1…8` — Jump to modules  
- `Ctrl+L` — Toggle theme  
- `Ctrl+H` — History · `Ctrl+,` — Settings · `F1` — Help  

## License

MIT — educational use for CE 474 encouraged.
