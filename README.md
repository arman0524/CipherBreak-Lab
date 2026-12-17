# CipherBreak Lab — Educational Brute-Force Attack Simulator & Password Resilience Platform

> **Capstone Project | Cyber Security — Ethical Hacking Awareness**
> **Disclaimer:** CipherBreak Lab is strictly an educational cybersecurity simulation tool. All attack simulations run inside an isolated local hash/authentication sandbox and never target external networks, websites, or third-party accounts.

## Overview
**CipherBreak Lab** demonstrates how weak, predictable passwords are compromised by automated brute-force, dictionary, and hybrid rule-based attacks—and how modern cryptographic hashing (`bcrypt`) and defensive controls (rate limiting & account lockout) neutralize those threats.

## Key Features
1. **Isolated Brute-Force Simulation Engine**: Supports **Dictionary**, **Hybrid (Leetspeak + Suffixes)**, and **Incremental Charset** attack modes against MD5, SHA-256, and bcrypt targets.
2. **Real-Time Password Entropy & Crack-Time Analyzer**: Calculates Shannon/keyspace entropy bits, character diversity, common-wordlist exposure, and estimated crack times across online and GPU offline rigs.
3. **Interactive Defense & Hash Benchmark Lab**: Toggles server-side rate limiting (lockout after 5 failed attempts) and benchmarks MD5 vs. SHA-256 vs. bcrypt hashing cost live.
4. **Learner Registration & Backend Encryption**: Registers lab participants in SQLite with `bcrypt`-salted password hashing (no plaintext storage).
5. **Analytics Dashboard & SQLite Audit Inspector**: Visualizes simulation outcomes, crack rates, mode distributions, and raw persisted backend records.

## Technology Stack
- **Backend**: Python 3.12, FastAPI, Uvicorn, Pydantic v2, `bcrypt`
- **Database**: SQLite (`cipherbreak.db`)
- **Frontend**: HTML5, CSS3 (Dark Cyber Lab UI), Vanilla JavaScript + SVG Data Visualizations
- **Testing**: `pytest`, `httpx` / FastAPI `TestClient`
- **Documentation**: ReportLab PDF Generator

## Quick Start
```powershell
# 1. Create and activate virtual environment
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run unit & integration tests
pytest -v

# 4. Start the application server
uvicorn backend.main:app --reload --port 8000
```
Open `http://127.0.0.1:8000` in your browser.
