"""FastAPI application entry point for CipherBreak Lab."""

import sqlite3
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from backend.analyzer import analyze_password
from backend.database import (
    get_dashboard_stats,
    init_db,
    list_learners,
    list_simulation_runs,
    register_learner,
    save_simulation_run,
)
from backend.models import (
    DashboardStats,
    HashBenchmarkItem,
    HashBenchmarkRequest,
    PasswordAnalyzeRequest,
    PasswordAnalyzeResponse,
    SimulationRequest,
    SimulationResult,
    UserProfileResponse,
    UserRegistrationRequest,
)
from backend.simulator import benchmark_hash_algorithms, run_brute_force_simulation

FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"


@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Initialize SQLite database on application startup."""
    init_db()
    yield


app = FastAPI(
    title="CipherBreak Lab — Ethical Brute-Force Simulator",
    description="Educational cybersecurity platform demonstrating brute-force attack mechanics, hashing cost, and defense controls.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health_check() -> dict:
    """Simple health check endpoint."""
    return {"status": "ok", "service": "CipherBreak Lab"}


@app.post("/api/simulate", response_model=SimulationResult)
def create_simulation(req: SimulationRequest) -> SimulationResult:
    """Run an isolated brute-force simulation and persist the audit log."""
    sim = run_brute_force_simulation(
        password=req.password,
        attack_mode=req.attack_mode,
        hash_algorithm=req.hash_algorithm,
        rate_limit_enabled=req.rate_limit_enabled,
        max_attempts=req.max_attempts,
    )
    analysis = analyze_password(req.password)
    created_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

    record = {
        "target_label": req.target_label,
        "attack_mode": req.attack_mode,
        "hash_algorithm": req.hash_algorithm,
        "rate_limit_enabled": req.rate_limit_enabled,
        "cracked": sim["cracked"],
        "blocked_by_defense": sim["blocked_by_defense"],
        "matched_password": sim["matched_password"],
        "target_hash_preview": sim["target_hash_preview"],
        "attempts": sim["attempts"],
        "elapsed_ms": sim["elapsed_ms"],
        "attempts_per_sec": sim["attempts_per_sec"],
        "entropy_bits": analysis.entropy_bits,
        "strength_label": analysis.strength_label,
        "estimated_offline_crack_time": analysis.crack_times["Offline GPU Rig (MD5 10B/sec)"],
        "recommendations": analysis.recommendations,
        "sample_attempts": sim["sample_attempts"],
        "created_at": created_at,
    }
    run_id = save_simulation_run(record)
    return SimulationResult(run_id=run_id, **record)


@app.get("/api/simulations", response_model=list[SimulationResult])
def get_simulations(limit: int = 25) -> list[SimulationResult]:
    """Retrieve persisted simulation runs from SQLite."""
    rows = list_simulation_runs(limit=min(max(limit, 1), 100))
    return [SimulationResult(**r) for r in rows]


@app.post("/api/analyze", response_model=PasswordAnalyzeResponse)
def analyze_password_endpoint(req: PasswordAnalyzeRequest) -> PasswordAnalyzeResponse:
    """Analyze password entropy, character diversity, and crack-time estimates."""
    return analyze_password(req.password)


@app.post("/api/benchmark", response_model=list[HashBenchmarkItem])
def benchmark_endpoint(req: HashBenchmarkRequest) -> list[HashBenchmarkItem]:
    """Benchmark MD5, SHA-256, and bcrypt hashing speed."""
    return benchmark_hash_algorithms(req.sample_password, req.iterations)


@app.post("/api/learners", response_model=UserProfileResponse)
def create_learner(req: UserRegistrationRequest) -> UserProfileResponse:
    """Register an educational lab learner with bcrypt-hashed credentials."""
    try:
        learner = register_learner(req.username, req.role, req.password)
        return UserProfileResponse(**learner)
    except sqlite3.IntegrityError:
        raise HTTPException(status_code=409, detail="Username already registered.")


@app.get("/api/learners", response_model=list[UserProfileResponse])
def get_learners() -> list[UserProfileResponse]:
    """List registered learners from SQLite."""
    return [UserProfileResponse(**l) for l in list_learners()]


@app.get("/api/stats", response_model=DashboardStats)
def get_stats() -> DashboardStats:
    """Return aggregated analytics for the dashboard."""
    return DashboardStats(**get_dashboard_stats())


if FRONTEND_DIR.exists():
    app.mount("/", StaticFiles(directory=str(FRONTEND_DIR), html=True), name="frontend")
