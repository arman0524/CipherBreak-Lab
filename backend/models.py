"""Pydantic schemas for CipherBreak Lab API."""

from typing import Literal, Optional
from pydantic import BaseModel, Field


AttackMode = Literal["dictionary", "hybrid", "incremental"]
HashAlgorithm = Literal["md5", "sha256", "bcrypt"]


class SimulationRequest(BaseModel):
    """Request payload to run an isolated brute-force simulation."""

    target_label: str = Field(
        default="Demo Account",
        min_length=1,
        max_length=64,
        description="Friendly label for the sandboxed target profile.",
    )
    password: str = Field(
        ...,
        min_length=1,
        max_length=32,
        description="Target password to test inside the isolated local sandbox.",
    )
    attack_mode: AttackMode = Field(
        default="dictionary",
        description="Simulation strategy: dictionary, hybrid (leetspeak/suffixes), or incremental charset.",
    )
    hash_algorithm: HashAlgorithm = Field(
        default="sha256",
        description="Hashing algorithm simulated for verification.",
    )
    rate_limit_enabled: bool = Field(
        default=False,
        description="Simulate server-side rate limiting / account lockout after 5 failed attempts.",
    )
    max_attempts: int = Field(
        default=25000,
        ge=10,
        le=200000,
        description="Safety cap on maximum attempts per simulation run.",
    )


class AttemptSample(BaseModel):
    """Sampled attempt log entry for UI visualization."""

    attempt_no: int
    candidate: str
    matched: bool


class SimulationResult(BaseModel):
    """Result of a completed brute-force simulation."""

    run_id: int
    target_label: str
    attack_mode: AttackMode
    hash_algorithm: HashAlgorithm
    rate_limit_enabled: bool
    cracked: bool
    blocked_by_defense: bool
    matched_password: Optional[str] = None
    target_hash_preview: str
    attempts: int
    elapsed_ms: float
    attempts_per_sec: float
    entropy_bits: float
    strength_label: str
    estimated_offline_crack_time: str
    recommendations: list[str]
    sample_attempts: list[AttemptSample]
    created_at: str


class PasswordAnalyzeRequest(BaseModel):
    """Request payload for instant password resilience analysis."""

    password: str = Field(..., min_length=1, max_length=128)


class PasswordAnalyzeResponse(BaseModel):
    """Detailed password strength, entropy, and crack-time breakdown."""

    length: int
    charset_size: int
    has_lower: bool
    has_upper: bool
    has_digits: bool
    has_symbols: bool
    entropy_bits: float
    score_100: int
    strength_label: str
    in_common_wordlist: bool
    crack_times: dict[str, str]
    recommendations: list[str]


class HashBenchmarkRequest(BaseModel):
    """Request to benchmark hashing cost across MD5, SHA-256, and bcrypt."""

    sample_password: str = Field(default="P@ssw0rd2025", min_length=1, max_length=64)
    iterations: int = Field(default=50, ge=5, le=200)


class HashBenchmarkItem(BaseModel):
    algorithm: str
    total_ms: float
    avg_ms_per_hash: float
    hashes_per_sec: float
    security_rating: str
    notes: str


class UserRegistrationRequest(BaseModel):
    """Educational lab learner registration."""

    username: str = Field(..., min_length=3, max_length=32)
    role: Literal["Student", "Educator", "Security Analyst"] = "Student"
    password: str = Field(..., min_length=4, max_length=64)


class UserProfileResponse(BaseModel):
    id: int
    username: str
    role: str
    password_hash_preview: str
    entropy_bits: float
    strength_label: str
    created_at: str


class DashboardStats(BaseModel):
    total_simulations: int
    cracked_count: int
    defended_count: int
    avg_attempts: float
    avg_entropy_bits: float
    registered_learners: int
    mode_breakdown: dict[str, int]
    algorithm_breakdown: dict[str, int]
