# Installation Guide

## Prerequisites

- **Python 3.12 or newer** (3.12–3.14 tested)
- **pip** and **venv**
- Optional: [Graphviz](https://graphviz.org/download/) system binary for PNG proof trees
- Optional: `z3-solver` pip package for Z3 SAT backend
- Optional: `minisat` on `PATH` for MiniSAT backend

## Steps (Windows)

```powershell
cd "C:\path\to\LOCS Assignment"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install --upgrade pip
pip install -r requirements.txt
python main.py
```

## Steps (macOS / Linux)

```bash
cd logic-toolkit
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

### Website (browser)

```powershell
pip install -r requirements.txt
python run_web.py
```

Then open http://127.0.0.1:8000

## Verify installation

```bash
pytest -v
python -c "from logic_toolkit.parser import parse_formula; print(parse_formula('P → Q'))"
```

## Optional extras

```bash
pip install z3-solver
# Graphviz: install from https://graphviz.org and ensure `dot` is on PATH
```

## Troubleshooting

| Issue | Fix |
|-------|-----|
| `PySide6` import error | Reinstall: `pip install --force-reinstall PySide6` |
| Blank window on remote desktop | Set `QT_OPENGL=software` |
| PDF export fails | `pip install reportlab` |
| NLTK warnings | Safe to ignore; pattern translator works without corpora |

## Database location

History is stored in `database/logic_toolkit.db` (created automatically on first run).
