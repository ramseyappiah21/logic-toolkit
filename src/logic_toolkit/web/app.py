"""FastAPI application: REST API + static website for Logic Toolkit."""

from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from ..database.history import HistoryDatabase
from ..engine.reasoning import ReasoningEngine
from . import serializers as ser

ROOT = Path(__file__).resolve().parents[3]
WEB_DIR = ROOT / "web"
STATIC_DIR = WEB_DIR / "static"


class FormulaIn(BaseModel):
    formula: str = Field(..., min_length=1)


class EquivalenceIn(BaseModel):
    formula_a: str = Field(..., min_length=1)
    formula_b: str = Field(..., min_length=1)


class ResolutionIn(BaseModel):
    premises: list[str] = Field(default_factory=list)
    conclusion: str = Field(..., min_length=1)


class SatIn(BaseModel):
    formula: str = Field(..., min_length=1)
    engine: str = "DPLL"


class PredicateIn(BaseModel):
    english: str = Field(..., min_length=1)


class ProofIn(BaseModel):
    premises: list[str] = Field(default_factory=list)
    conclusion: str = Field(..., min_length=1)
    method: str = "direct"


class ConfirmPredicateIn(BaseModel):
    english: str
    formula: str


def create_app(*, serve_frontend: bool = True) -> FastAPI:
    app = FastAPI(
        title="Logic Toolkit",
        description="Intelligent Logic Verification and Automated Reasoning Toolkit (Web)",
        version="1.0.0",
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_methods=["*"],
        allow_headers=["*"],
    )

    engine = ReasoningEngine()
    db = HistoryDatabase()

    def save(module: str, inp: str, out: str) -> None:
        if db.get_setting("auto_save", "1") == "1":
            db.add_history(module, inp, out)

    # ------------------------------------------------------------------
    # API
    # ------------------------------------------------------------------

    @app.get("/api/health")
    def health() -> dict:
        return {"status": "ok", "app": "Logic Toolkit Web"}

    @app.post("/api/validate")
    def validate(body: FormulaIn) -> dict:
        resp = engine.validate(body.formula)
        return {
            "ok": resp.ok,
            "message": resp.message,
            "data": ser.serialize_validation(resp.data) if resp.data else None,
        }

    @app.post("/api/truth-table")
    def truth_table(body: FormulaIn) -> dict:
        resp = engine.truth_table(body.formula)
        if not resp.ok:
            raise HTTPException(400, resp.message)
        data = ser.serialize_truth_table(resp.data)
        save("truth_table", body.formula, data["explanation"])
        return {"ok": True, "data": data}

    @app.post("/api/equivalence")
    def equivalence(body: EquivalenceIn) -> dict:
        resp = engine.equivalence(body.formula_a, body.formula_b)
        if not resp.ok:
            raise HTTPException(400, resp.message)
        data = ser.serialize_equivalence(resp.data)
        save(
            "equivalence",
            f"{body.formula_a} | {body.formula_b}",
            data["explanation"],
        )
        return {"ok": True, "data": data}

    @app.post("/api/cnf")
    def cnf(body: FormulaIn) -> dict:
        resp = engine.cnf(body.formula)
        if not resp.ok:
            raise HTTPException(400, resp.message)
        data = ser.serialize_cnf(resp.data)
        save("cnf", body.formula, data["explanation"])
        return {"ok": True, "data": data}

    @app.post("/api/resolution")
    def resolution(body: ResolutionIn) -> dict:
        premises = [p.strip() for p in body.premises if p.strip()]
        resp = engine.resolution(premises, body.conclusion)
        if not resp.ok:
            raise HTTPException(400, resp.message)
        data = ser.serialize_resolution(resp.data)
        save(
            "resolution",
            f"premises={premises}; conclusion={body.conclusion}",
            data["explanation"],
        )
        return {"ok": True, "data": data}

    @app.post("/api/sat")
    def sat(body: SatIn) -> dict:
        resp = engine.sat(body.formula, engine=body.engine)
        if not resp.ok:
            raise HTTPException(400, resp.message)
        data = ser.serialize_sat(resp.data)
        save("sat", body.formula, data["explanation"])
        return {"ok": True, "data": data}

    @app.post("/api/predicate")
    def predicate(body: PredicateIn) -> dict:
        resp = engine.predicate(body.english)
        if not resp.ok:
            raise HTTPException(400, resp.message)
        data = ser.serialize_predicate(resp.data)
        return {"ok": True, "data": data}

    @app.post("/api/predicate/confirm")
    def predicate_confirm(body: ConfirmPredicateIn) -> dict:
        msg = f"Confirmed:\n{body.english}\n↓\n{body.formula}"
        save("predicate", body.english, body.formula)
        return {"ok": True, "message": msg}

    @app.post("/api/proof")
    def proof(body: ProofIn) -> dict:
        premises = [p.strip() for p in body.premises if p.strip()]
        resp = engine.proof(premises, body.conclusion, method=body.method)
        if not resp.ok:
            raise HTTPException(400, resp.message)
        data = ser.serialize_proof(resp.data)
        save("proof", f"{premises} ⊢ {body.conclusion}", data["explanation"])
        return {"ok": True, "data": data}

    @app.get("/api/history")
    def history(q: str = "", limit: int = 50) -> dict:
        entries = db.search_history(q, limit) if q.strip() else db.list_history(limit)
        return {
            "ok": True,
            "data": [
                {
                    "id": e.id,
                    "module": e.module,
                    "input_text": e.input_text,
                    "output_text": e.output_text,
                    "created_at": e.created_at,
                }
                for e in entries
            ],
        }

    @app.delete("/api/history")
    def clear_history() -> dict:
        db.clear_history()
        return {"ok": True}

    # ------------------------------------------------------------------
    # Static website (local `python run_web.py` only — Vercel uses /public)
    # ------------------------------------------------------------------

    if serve_frontend:
        if STATIC_DIR.exists():
            app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

        index_path = WEB_DIR / "index.html"

        @app.get("/")
        def index() -> FileResponse:
            if not index_path.exists():
                raise HTTPException(404, "Website not found. Expected web/index.html")
            return FileResponse(index_path)

        @app.get("/{path:path}")
        def spa_fallback(path: str) -> FileResponse:
            blocked = ("api/", "static/", "docs", "redoc", "openapi.json")
            if path.startswith(blocked) or path in {"docs", "redoc", "openapi.json"}:
                raise HTTPException(404)
            if index_path.exists():
                return FileResponse(index_path)
            raise HTTPException(404)

    return app


app = create_app()
