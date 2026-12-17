"""Unit tests for the brute-force simulation and password analysis engines."""

from backend.analyzer import analyze_password
from backend.simulator import benchmark_hash_algorithms, run_brute_force_simulation


def test_dictionary_attack_cracks_weak_password():
    result = run_brute_force_simulation(
        password="password",
        attack_mode="dictionary",
        hash_algorithm="sha256",
        rate_limit_enabled=False,
        max_attempts=5000,
    )
    assert result["cracked"] is True
    assert result["matched_password"] == "password"
    assert result["attempts"] >= 1


def test_hybrid_attack_cracks_leetspeak_suffix():
    result = run_brute_force_simulation(
        password="P@ssw0rd2025",
        attack_mode="hybrid",
        hash_algorithm="md5",
        rate_limit_enabled=False,
        max_attempts=10000,
    )
    assert result["cracked"] is True
    assert result["matched_password"] == "P@ssw0rd2025"


def test_incremental_attack_cracks_numeric_pin():
    result = run_brute_force_simulation(
        password="042",
        attack_mode="incremental",
        hash_algorithm="sha256",
        rate_limit_enabled=False,
        max_attempts=5000,
    )
    assert result["cracked"] is True
    assert result["matched_password"] == "042"


def test_rate_limit_blocks_brute_force():
    result = run_brute_force_simulation(
        password="admin123",
        attack_mode="dictionary",
        hash_algorithm="sha256",
        rate_limit_enabled=True,
        max_attempts=5000,
    )
    assert result["cracked"] is False
    assert result["blocked_by_defense"] is True
    assert result["attempts"] == 5


def test_password_analyzer_differentiates_weak_vs_strong():
    weak = analyze_password("123456")
    strong = analyze_password("K9#mP2$vL8!qR4zX")
    assert weak.in_common_wordlist is True
    assert weak.score_100 < 20
    assert strong.entropy_bits > 80
    assert strong.score_100 >= 90


def test_hash_benchmark_returns_three_algorithms():
    items = benchmark_hash_algorithms("TestPass123!", iterations=10)
    assert len(items) == 3
    names = [i.algorithm for i in items]
    assert any("MD5" in n for n in names)
    assert any("SHA-256" in n for n in names)
    assert any("bcrypt" in n for n in names)
