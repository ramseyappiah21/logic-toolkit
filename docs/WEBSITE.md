# Website Guide

The Logic Toolkit includes a **web UI** in addition to the desktop PySide6 app. Both share the same reasoning engine (`src/logic_toolkit`).

## Run the website locally

```powershell
cd "C:\Users\ramse\source\repos\LOCS Assignment"
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python run_web.py
```

Open **http://127.0.0.1:8000**

## Deploy on Vercel

Configured via `vercel.json`, `api/index.py`, and a build step that copies `web/` → `public/`.

```bash
npm i -g vercel
vercel login
vercel --prod
```

Or import **ramseyappiah21/logic-toolkit** at [vercel.com/new](https://vercel.com/new).

**Note:** History on Vercel uses ephemeral `/tmp` storage (clears between cold starts). Local SQLite is unchanged.

## Desktop app

```powershell
python main.py
```

## API

Local docs: http://127.0.0.1:8000/docs

| Method | Path | Purpose |
|--------|------|---------|
| POST | `/api/truth-table` | Truth table |
| POST | `/api/equivalence` | Equivalence |
| POST | `/api/cnf` | CNF / DNF |
| POST | `/api/resolution` | Resolution |
| POST | `/api/sat` | SAT |
| POST | `/api/predicate` | English → FOL |
| POST | `/api/proof` | Proof assistant |
| GET | `/api/history` | History |
