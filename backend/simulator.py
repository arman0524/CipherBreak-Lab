"""Isolated ethical brute-force simulation and hash benchmarking engine."""

import hashlib
import itertools
import string
import time
from typing import Iterator

import bcrypt

from backend.models import AttemptSample, HashBenchmarkItem
from backend.wordlists import COMMON_PASSWORDS


LOCKOUT_THRESHOLD = 5

LEET_MAP = str.maketrans({"a": "@", "e": "3", "i": "1", "o": "0", "s": "$"})
HYBRID_SUFFIXES = ["", "1", "12", "123", "!", "@", "2024", "2025", "2026", "01", "99"]


def hash_password(password: str, algorithm: str) -> str:
    """Hash a password using the selected algorithm for sandbox verification."""
    raw = password.encode("utf-8")
    if algorithm == "md5":
        return hashlib.md5(raw).hexdigest()
    if algorithm == "sha256":
        return hashlib.sha256(raw).hexdigest()
    if algorithm == "bcrypt":
        return bcrypt.hashpw(raw, bcrypt.gensalt(rounds=4)).decode("utf-8")
    raise ValueError(f"Unsupported algorithm: {algorithm}")


def verify_hash(candidate: str, target_hash: str, algorithm: str) -> bool:
    """Verify a candidate password against the sandboxed target hash."""
    raw = candidate.encode("utf-8")
    if algorithm == "md5":
        return hashlib.md5(raw).hexdigest() == target_hash
    if algorithm == "sha256":
        return hashlib.sha256(raw).hexdigest() == target_hash
    if algorithm == "bcrypt":
        return bcrypt.checkpw(raw, target_hash.encode("utf-8"))
    return False


def generate_dictionary_candidates() -> Iterator[str]:
    """Yield common passwords and basic capitalization variants."""
    seen: set[str] = set()
    for word in COMMON_PASSWORDS:
        for variant in (word, word.capitalize(), word.upper()):
            if variant not in seen:
                seen.add(variant)
                yield variant


def generate_hybrid_candidates() -> Iterator[str]:
    """Yield dictionary words mutated with leetspeak and common suffixes."""
    seen: set[str] = set()
    for word in COMMON_PASSWORDS:
        bases = [word, word.capitalize(), word.translate(LEET_MAP), word.capitalize().translate(LEET_MAP)]
        for base in bases:
            for suffix in HYBRID_SUFFIXES:
                candidate = f"{base}{suffix}"
                if candidate not in seen:
                    seen.add(candidate)
                    yield candidate


def generate_incremental_candidates(target_hint_chars: str = "") -> Iterator[str]:
    """Yield incremental brute-force candidates from digits, lowercase, then alphanumeric."""
    # Start with numeric PINs (1-6 digits), then lowercase 1-4, then alphanumeric
    for length in range(1, 7):
        for combo in itertools.product(string.digits, repeat=length):
            yield "".join(combo)
    charset = string.ascii_lowercase + string.digits
    for length in range(1, 6):
        for combo in itertools.product(charset, repeat=length):
            yield "".join(combo)


def run_brute_force_simulation(
    password: str,
    attack_mode: str,
    hash_algorithm: str,
    rate_limit_enabled: bool,
    max_attempts: int,
) -> dict:
    """Execute an isolated brute-force simulation against a local hash target."""
    target_hash = hash_password(password, hash_algorithm)
    target_hash_preview = (
        f"{target_hash[:20]}..." if len(target_hash) > 20 else target_hash
    )

    if attack_mode == "dictionary":
        candidates = generate_dictionary_candidates()
    elif attack_mode == "hybrid":
        candidates = generate_hybrid_candidates()
    else:
        candidates = generate_incremental_candidates()

    # For bcrypt, cap max_attempts to keep educational demo responsive
    effective_cap = min(max_attempts, 250) if hash_algorithm == "bcrypt" else max_attempts

    attempts = 0
    cracked = False
    blocked_by_defense = False
    matched_password = None
    sample_attempts: list[AttemptSample] = []

    start = time.perf_counter()
    for candidate in candidates:
        if attempts >= effective_cap:
            break
        if rate_limit_enabled and attempts >= LOCKOUT_THRESHOLD:
            blocked_by_defense = True
            break

        attempts += 1
        matched = verify_hash(candidate, target_hash, hash_algorithm)

        # Keep first 12 attempts, periodic samples, and the final matching attempt
        if attempts <= 10 or matched or attempts % max(1, effective_cap // 20) == 0:
            if len(sample_attempts) < 25 or matched:
                sample_attempts.append(
                    AttemptSample(
                        attempt_no=attempts,
                        candidate=candidate,
                        matched=matched,
                    )
                )

        if matched:
            cracked = True
            matched_password = candidate
            break

    elapsed_ms = max(0.05, (time.perf_counter() - start) * 1000.0)
    attempts_per_sec = round((attempts / (elapsed_ms / 1000.0)), 2)

    return {
        "cracked": cracked,
        "blocked_by_defense": blocked_by_defense,
        "matched_password": matched_password,
        "target_hash_preview": target_hash_preview,
        "attempts": attempts,
        "elapsed_ms": round(elapsed_ms, 2),
        "attempts_per_sec": attempts_per_sec,
        "sample_attempts": sample_attempts,
    }


def benchmark_hash_algorithms(sample_password: str, iterations: int) -> list[HashBenchmarkItem]:
    """Benchmark MD5, SHA-256, and bcrypt to demonstrate computational defense."""
    results: list[HashBenchmarkItem] = []
    raw = sample_password.encode("utf-8")

    # 1. MD5
    t0 = time.perf_counter()
    for _ in range(iterations * 100):
        hashlib.md5(raw).hexdigest()
    md5_ms = max(0.01, (time.perf_counter() - t0) * 1000.0)
    md5_avg = md5_ms / (iterations * 100)
    results.append(
        HashBenchmarkItem(
            algorithm="MD5 (Unsalted)",
            total_ms=round(md5_ms, 3),
            avg_ms_per_hash=round(md5_avg, 6),
            hashes_per_sec=round(1000.0 / md5_avg, 0),
            security_rating="Broken / Unsafe",
            notes="Extremely fast; vulnerable to rainbow tables and billions of GPU guesses/sec.",
        )
    )

    # 2. SHA-256
    t0 = time.perf_counter()
    for _ in range(iterations * 100):
        hashlib.sha256(raw).hexdigest()
    sha_ms = max(0.01, (time.perf_counter() - t0) * 1000.0)
    sha_avg = sha_ms / (iterations * 100)
    results.append(
        HashBenchmarkItem(
            algorithm="SHA-256 (Fast Hash)",
            total_ms=round(sha_ms, 3),
            avg_ms_per_hash=round(sha_avg, 6),
            hashes_per_sec=round(1000.0 / sha_avg, 0),
            security_rating="Weak for Passwords",
            notes="Designed for data integrity, not password storage; too fast against GPU brute force.",
        )
    )

    # 3. bcrypt (adaptive cost)
    bcrypt_iters = min(iterations, 15)
    t0 = time.perf_counter()
    for _ in range(bcrypt_iters):
        bcrypt.hashpw(raw, bcrypt.gensalt(rounds=8))
    bc_ms = max(0.1, (time.perf_counter() - t0) * 1000.0)
    bc_avg = bc_ms / bcrypt_iters
    results.append(
        HashBenchmarkItem(
            algorithm="bcrypt (Salted, Cost 8)",
            total_ms=round(bc_ms, 2),
            avg_ms_per_hash=round(bc_avg, 3),
            hashes_per_sec=round(1000.0 / bc_avg, 1),
            security_rating="Strong (Recommended)",
            notes="Built-in random salt + configurable work factor slows attackers by orders of magnitude.",
        )
    )

    return results
