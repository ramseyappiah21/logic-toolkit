# Website Guide

The Logic Toolkit includes a **web UI** in addition to the desktop PySide6 app. Both share the same reasoning engine (`src/logic_toolkit`).

## Run the website

```powershell
cd "C:\Users\ramse\source\repos\LOCS Assignment"
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python run_web.py
```

Open **http://127.0.0.1:8000** in your browser.

## Run the desktop app (unchanged)

```powershell
python main.py
```

## API

Interactive docs: http://127.0.0.1:8000/docs

| Method | Path | Purpose |
|--------|------|---------|
| POST | `/api/truth-table` | Truth table |
| POST | `/api/equivalence` | Equivalence check |
| POST | `/api/cnf` | CNF / DNF |
| POST | `/api/resolution` | Resolution prover |
| POST | `/api/sat` | SAT solver |
| POST | `/api/predicate` | English → FOL |
| POST | `/api/proof` | Proof assistant |
| GET | `/api/history` | History list / search |

## Layout

```
web/
├── index.html
└── static/
    ├── css/styles.css
    └── js/app.js
src/logic_toolkit/web/
├── app.py           # FastAPI app
└── serializers.py
run_web.py           # Entry point
```
