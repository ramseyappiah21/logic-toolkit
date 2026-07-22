# Developer Guide

## Setup

```bash
python -m venv .venv
source .venv/bin/activate  # or .venv\Scripts\activate
pip install -r requirements.txt
pytest -v
```

## Coding conventions

- Python 3.12+ type hints
- Packages under `src/logic_toolkit`
- One module file per reasoning feature
- GUI pages stay thin: call `ReasoningEngine`, format results

## Adding a new logic module

1. Implement pure functions in `modules/my_feature.py`.
2. Export from `modules/__init__.py`.
3. Add a method on `ReasoningEngine`.
4. Create `gui/pages/my_feature_page.py`.
5. Register the page in `MainWindow`.
6. Write tests under `tests/`.

## Running a single test file

```bash
pytest tests/test_parser.py -v
```

## GUI debugging

```bash
set QT_QPA_PLATFORM=offscreen   # headless
python main.py
```

## Git workflow

```bash
git init
git add .
git commit -m "Initial commit: Logic Verification Toolkit"
```

Keep secrets out of the repo; the SQLite DB is local and gitignored if desired.
