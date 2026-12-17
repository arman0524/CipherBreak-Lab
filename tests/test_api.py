"""Integration tests for FastAPI endpoints and SQLite persistence."""

from fastapi.testclient import TestClient

from backend.main import app


def test_health_and_dashboard_stats():
    with TestClient(app) as client:
        res = client.get("/api/health")
        assert res.status_code == 200
        assert res.json()["status"] == "ok"

        stats = client.get("/api/stats")
        assert stats.status_code == 200
        body = stats.json()
        assert body["total_simulations"] >= 3
        assert "mode_breakdown" in body


def test_simulation_endpoint_persists_to_db():
    with TestClient(app) as client:
        res = client.post(
            "/api/simulate",
            json={
                "target_label": "Pytest Target",
                "password": "qwerty",
                "attack_mode": "dictionary",
                "hash_algorithm": "sha256",
                "rate_limit_enabled": False,
                "max_attempts": 1000,
            },
        )
        assert res.status_code == 200
        data = res.json()
        assert data["cracked"] is True
        assert data["run_id"] > 0

        logs = client.get("/api/simulations?limit=5").json()
        assert any(r["run_id"] == data["run_id"] for r in logs)


def test_analyze_and_benchmark_endpoints():
    with TestClient(app) as client:
        a = client.post("/api/analyze", json={"password": "Welcome2025!"})
        assert a.status_code == 200
        assert a.json()["entropy_bits"] > 0

        b = client.post("/api/benchmark", json={"sample_password": "Demo123!", "iterations": 10})
        assert b.status_code == 200
        assert len(b.json()) == 3
