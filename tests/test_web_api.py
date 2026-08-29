"""API smoke tests for the web layer."""

from fastapi.testclient import TestClient

from logic_toolkit.web.app import create_app


client = TestClient(create_app())


def test_health():
    r = client.get("/api/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_index():
    r = client.get("/")
    assert r.status_code == 200
    assert b"Logic Toolkit" in r.content


def test_truth_table_api():
    r = client.post("/api/truth-table", json={"formula": "P | ~P"})
    assert r.status_code == 200
    data = r.json()["data"]
    assert data["classification"] == "tautology"


def test_equivalence_api():
    r = client.post(
        "/api/equivalence",
        json={"formula_a": "P -> Q", "formula_b": "~P | Q"},
    )
    assert r.status_code == 200
    assert r.json()["data"]["equivalent"] is True


def test_bad_formula():
    r = client.post("/api/truth-table", json={"formula": "P &"})
    assert r.status_code == 400
