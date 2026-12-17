"""Password entropy, charset analysis, and defense recommendation engine."""

import math
import string
from backend.models import PasswordAnalyzeResponse
from backend.wordlists import COMMON_PASSWORD_SET


def format_duration(seconds: float) -> str:
    """Convert a duration in seconds into a human-readable string."""
    if seconds < 0.001:
        return "Instant (< 1 ms)"
    if seconds < 1:
        return f"{seconds * 1000:.1f} ms"
    if seconds < 60:
        return f"{seconds:.1f} seconds"
    minutes = seconds / 60
    if minutes < 60:
        return f"{minutes:.1f} minutes"
    hours = minutes / 60
    if hours < 24:
        return f"{hours:.1f} hours"
    days = hours / 24
    if days < 365:
        return f"{days:.1f} days"
    years = days / 365.25
    if years < 1000:
        return f"{years:.1f} years"
    if years < 1_000_000:
        return f"{years / 1000:.1f}k years"
    if years < 1_000_000_000:
        return f"{years / 1_000_000:.1f}M years"
    return "Centuries+"


def analyze_password(password: str) -> PasswordAnalyzeResponse:
    """Analyze password entropy, character diversity, and estimated crack times."""
    has_lower = any(c in string.ascii_lowercase for c in password)
    has_upper = any(c in string.ascii_uppercase for c in password)
    has_digits = any(c in string.digits for c in password)
    has_symbols = any(c in string.punctuation or c == " " for c in password)

    charset_size = 0
    if has_lower:
        charset_size += 26
    if has_upper:
        charset_size += 26
    if has_digits:
        charset_size += 10
    if has_symbols:
        charset_size += 33
    if charset_size == 0:
        charset_size = 26

    length = len(password)
    raw_entropy = length * math.log2(charset_size)
    in_common = password.lower() in COMMON_PASSWORD_SET

    # Penalize dictionary words heavily in effective entropy
    effective_entropy = min(raw_entropy, 14.0) if in_common else raw_entropy
    effective_entropy = round(effective_entropy, 2)

    # Score out of 100
    score = min(100, int((effective_entropy / 80.0) * 100))
    if in_common:
        score = min(score, 15)

    if effective_entropy < 28 or in_common:
        strength_label = "Critical (Very Weak)"
    elif effective_entropy < 40:
        strength_label = "Weak"
    elif effective_entropy < 60:
        strength_label = "Moderate"
    elif effective_entropy < 80:
        strength_label = "Strong"
    else:
        strength_label = "Very Strong"

    # Estimated search space (average is half the keyspace)
    keyspace = 10_000 if in_common else (charset_size ** min(length, 24))
    avg_guesses = max(1, keyspace / 2)

    crack_times = {
        "Online (Rate-Limited 10/sec)": format_duration(avg_guesses / 10),
        "Offline CPU (SHA-256 10M/sec)": format_duration(avg_guesses / 10_000_000),
        "Offline GPU Rig (MD5 10B/sec)": format_duration(avg_guesses / 10_000_000_000),
        "Salted bcrypt (Cost 12, 1k/sec)": format_duration(avg_guesses / 1_000),
    }

    recommendations: list[str] = []
    if in_common:
        recommendations.append(
            "Avoid known dictionary passwords; attackers test top wordlists in milliseconds."
        )
    if length < 12:
        recommendations.append(
            f"Increase password length from {length} to at least 12-16 characters."
        )
    if not has_upper:
        recommendations.append("Add uppercase letters (A-Z) to expand the character space.")
    if not has_digits:
        recommendations.append("Include numeric digits (0-9) in non-predictable positions.")
    if not has_symbols:
        recommendations.append("Include special symbols (!@#$%^&*) to resist hybrid rule attacks.")
    if not recommendations:
        recommendations.append(
            "Excellent password hygiene! Pair with Multi-Factor Authentication (MFA) and bcrypt/Argon2id."
        )

    return PasswordAnalyzeResponse(
        length=length,
        charset_size=charset_size,
        has_lower=has_lower,
        has_upper=has_upper,
        has_digits=has_digits,
        has_symbols=has_symbols,
        entropy_bits=effective_entropy,
        score_100=score,
        strength_label=strength_label,
        in_common_wordlist=in_common,
        crack_times=crack_times,
        recommendations=recommendations,
    )
