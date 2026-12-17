"""SQLite database persistence for simulation runs, audit logs, and learner profiles."""

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from backend.analyzer import analyze_password
from backend.simulator import hash_password

DB_PATH = Path(__file__).resolve().parent.parent / "cipherbreak.db"


def get_connection(db_path: Path = DB_PATH) -> sqlite3.Connection:
    """Create a SQLite connection with row factory enabled."""
    conn = sqlite3.connect(str(db_path), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path: Path = DB_PATH) -> None:
    """Initialize database tables and seed sample educational records if empty."""
    conn = get_connection(db_path)
    try:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS simulation_runs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                target_label TEXT NOT NULL,
                attack_mode TEXT NOT NULL,
                hash_algorithm TEXT NOT NULL,
                rate_limit_enabled INTEGER NOT NULL,
                cracked INTEGER NOT NULL,
                blocked_by_defense INTEGER NOT NULL,
                matched_password TEXT,
                target_hash_preview TEXT NOT NULL,
                attempts INTEGER NOT NULL,
                elapsed_ms REAL NOT NULL,
                attempts_per_sec REAL NOT NULL,
                entropy_bits REAL NOT NULL,
                strength_label TEXT NOT NULL,
                estimated_offline_crack_time TEXT NOT NULL,
                recommendations_json TEXT NOT NULL,
                sample_attempts_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS learners (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                role TEXT NOT NULL,
                password_hash_preview TEXT NOT NULL,
                entropy_bits REAL NOT NULL,
                strength_label TEXT NOT NULL,
                created_at TEXT NOT NULL
            );
            """
        )
        conn.commit()

        # Seed initial educational records if empty so dashboard is immediately rich
        count = conn.execute("SELECT COUNT(*) FROM simulation_runs").fetchone()[0]
        if count == 0:
            now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
            seed_runs = [
                (
                    "Legacy Portal Admin",
                    "dictionary",
                    "md5",
                    0,
                    1,
                    0,
                    "admin123",
                    "0192023a7bbd73250516...",
                    108,
                    0.42,
                    257142.8,
                    14.0,
                    "Critical (Very Weak)",
                    "Instant (< 1 ms)",
                    json.dumps(["Avoid known dictionary passwords; attackers test top wordlists in milliseconds."]),
                    json.dumps([{"attempt_no": 1, "candidate": "123456", "matched": False}, {"attempt_no": 108, "candidate": "admin123", "matched": True}]),
                    now,
                ),
                (
                    "Student LMS Account",
                    "hybrid",
                    "sha256",
                    0,
                    1,
                    0,
                    "P@ssw0rd2025",
                    "8c6976e5b5410415bde9...",
                    412,
                    1.85,
                    222702.7,
                    38.5,
                    "Weak",
                    "12.4 seconds",
                    json.dumps(["Avoid predictable leetspeak substitutions and year suffixes."]),
                    json.dumps([{"attempt_no": 1, "candidate": "123456", "matched": False}, {"attempt_no": 412, "candidate": "P@ssw0rd2025", "matched": True}]),
                    now,
                ),
                (
                    "Hardened Vault Demo",
                    "dictionary",
                    "bcrypt",
                    1,
                    0,
                    1,
                    None,
                    "$2b$04$k9xP2mQ8vL1z...",
                    5,
                    12.4,
                    403.2,
                    74.2,
                    "Strong",
                    "4.2k years",
                    json.dumps(["Excellent password hygiene! Pair with Multi-Factor Authentication (MFA) and bcrypt/Argon2id."]),
                    json.dumps([{"attempt_no": 1, "candidate": "123456", "matched": False}, {"attempt_no": 5, "candidate": "123456789", "matched": False}]),
                    now,
                ),
            ]
            conn.executemany(
                """
                INSERT INTO simulation_runs (
                    target_label, attack_mode, hash_algorithm, rate_limit_enabled,
                    cracked, blocked_by_defense, matched_password, target_hash_preview,
                    attempts, elapsed_ms, attempts_per_sec, entropy_bits,
                    strength_label, estimated_offline_crack_time,
                    recommendations_json, sample_attempts_json, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                seed_runs,
            )

            learner_count = conn.execute("SELECT COUNT(*) FROM learners").fetchone()[0]
            if learner_count == 0:
                a1 = analyze_password("CyberLab#2026!")
                h1 = hash_password("CyberLab#2026!", "bcrypt")
                conn.execute(
                    """
                    INSERT INTO learners (username, role, password_hash_preview, entropy_bits, strength_label, created_at)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    ("capstone_demo", "Student", f"{h1[:22]}...", a1.entropy_bits, a1.strength_label, now),
                )
            conn.commit()
    finally:
        conn.close()


def save_simulation_run(data: dict, db_path: Path = DB_PATH) -> int:
    """Persist a simulation run and return its row ID."""
    conn = get_connection(db_path)
    try:
        cur = conn.execute(
            """
            INSERT INTO simulation_runs (
                target_label, attack_mode, hash_algorithm, rate_limit_enabled,
                cracked, blocked_by_defense, matched_password, target_hash_preview,
                attempts, elapsed_ms, attempts_per_sec, entropy_bits,
                strength_label, estimated_offline_crack_time,
                recommendations_json, sample_attempts_json, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                data["target_label"],
                data["attack_mode"],
                data["hash_algorithm"],
                1 if data["rate_limit_enabled"] else 0,
                1 if data["cracked"] else 0,
                1 if data["blocked_by_defense"] else 0,
                data["matched_password"],
                data["target_hash_preview"],
                data["attempts"],
                data["elapsed_ms"],
                data["attempts_per_sec"],
                data["entropy_bits"],
                data["strength_label"],
                data["estimated_offline_crack_time"],
                json.dumps(data["recommendations"]),
                json.dumps([s.model_dump() if hasattr(s, "model_dump") else s for s in data["sample_attempts"]]),
                data["created_at"],
            ),
        )
        conn.commit()
        return int(cur.lastrowid)
    finally:
        conn.close()


def list_simulation_runs(limit: int = 25, db_path: Path = DB_PATH) -> list[dict]:
    """Return recent simulation runs from SQLite."""
    conn = get_connection(db_path)
    try:
        rows = conn.execute(
            "SELECT * FROM simulation_runs ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
        results = []
        for r in rows:
            results.append(
                {
                    "run_id": r["id"],
                    "target_label": r["target_label"],
                    "attack_mode": r["attack_mode"],
                    "hash_algorithm": r["hash_algorithm"],
                    "rate_limit_enabled": bool(r["rate_limit_enabled"]),
                    "cracked": bool(r["cracked"]),
                    "blocked_by_defense": bool(r["blocked_by_defense"]),
                    "matched_password": r["matched_password"],
                    "target_hash_preview": r["target_hash_preview"],
                    "attempts": r["attempts"],
                    "elapsed_ms": r["elapsed_ms"],
                    "attempts_per_sec": r["attempts_per_sec"],
                    "entropy_bits": r["entropy_bits"],
                    "strength_label": r["strength_label"],
                    "estimated_offline_crack_time": r["estimated_offline_crack_time"],
                    "recommendations": json.loads(r["recommendations_json"]),
                    "sample_attempts": json.loads(r["sample_attempts_json"]),
                    "created_at": r["created_at"],
                }
            )
        return results
    finally:
        conn.close()


def register_learner(username: str, role: str, password: str, db_path: Path = DB_PATH) -> dict:
    """Register a learner with bcrypt-hashed password in SQLite."""
    analysis = analyze_password(password)
    hashed = hash_password(password, "bcrypt")
    preview = f"{hashed[:22]}..."
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

    conn = get_connection(db_path)
    try:
        cur = conn.execute(
            """
            INSERT INTO learners (username, role, password_hash_preview, entropy_bits, strength_label, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (username, role, preview, analysis.entropy_bits, analysis.strength_label, now),
        )
        conn.commit()
        return {
            "id": int(cur.lastrowid),
            "username": username,
            "role": role,
            "password_hash_preview": preview,
            "entropy_bits": analysis.entropy_bits,
            "strength_label": analysis.strength_label,
            "created_at": now,
        }
    finally:
        conn.close()


def list_learners(db_path: Path = DB_PATH) -> list[dict]:
    """List registered learners (non-sensitive metadata & hash previews)."""
    conn = get_connection(db_path)
    try:
        rows = conn.execute("SELECT * FROM learners ORDER BY id DESC LIMIT 20").fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def get_dashboard_stats(db_path: Path = DB_PATH) -> dict:
    """Aggregate analytics across simulation_runs and learners."""
    conn = get_connection(db_path)
    try:
        row = conn.execute(
            """
            SELECT
                COUNT(*) AS total,
                COALESCE(SUM(cracked), 0) AS cracked_count,
                COALESCE(AVG(attempts), 0) AS avg_attempts,
                COALESCE(AVG(entropy_bits), 0) AS avg_entropy
            FROM simulation_runs
            """
        ).fetchone()
        total = int(row["total"])
        cracked = int(row["cracked_count"])
        learner_count = int(conn.execute("SELECT COUNT(*) FROM learners").fetchone()[0])

        modes = {
            r["attack_mode"]: int(r["cnt"])
            for r in conn.execute(
                "SELECT attack_mode, COUNT(*) AS cnt FROM simulation_runs GROUP BY attack_mode"
            ).fetchall()
        }
        algos = {
            r["hash_algorithm"]: int(r["cnt"])
            for r in conn.execute(
                "SELECT hash_algorithm, COUNT(*) AS cnt FROM simulation_runs GROUP BY hash_algorithm"
            ).fetchall()
        }

        return {
            "total_simulations": total,
            "cracked_count": cracked,
            "defended_count": total - cracked,
            "avg_attempts": round(float(row["avg_attempts"]), 1),
            "avg_entropy_bits": round(float(row["avg_entropy"]), 2),
            "registered_learners": learner_count,
            "mode_breakdown": modes,
            "algorithm_breakdown": algos,
        }
    finally:
        conn.close()
