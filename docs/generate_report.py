"""Generate the complete Capstone Project PDF report using ReportLab."""

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    Image,
    KeepTogether,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

BASE_DIR = Path(__file__).resolve().parent.parent
SCREENSHOTS_DIR = BASE_DIR / "docs" / "screenshots"
OUTPUT_PDF = BASE_DIR / "docs" / "CS _ CipherBreakLab _ Arman.pdf"


def build_pdf() -> Path:
    """Build the full Capstone Project PDF covering all 8 required sections."""
    doc = SimpleDocTemplate(
        str(OUTPUT_PDF),
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=36,
        bottomMargin=36,
        title="CS _ CipherBreakLab _ Arman",
        author="Arman",
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "DocTitle",
        parent=styles["Title"],
        fontSize=20,
        leading=24,
        textColor=colors.black,
        spaceAfter=4,
    )
    subtitle_style = ParagraphStyle(
        "DocSubtitle",
        parent=styles["Normal"],
        fontSize=10,
        leading=13,
        textColor=colors.black,
        spaceAfter=8,
    )
    h1_style = ParagraphStyle(
        "H1",
        parent=styles["Heading1"],
        fontSize=13,
        leading=16,
        textColor=colors.black,
        spaceBefore=10,
        spaceAfter=4,
        keepWithNext=True,
    )
    h2_style = ParagraphStyle(
        "H2",
        parent=styles["Heading2"],
        fontSize=10.5,
        leading=13,
        textColor=colors.black,
        spaceBefore=6,
        spaceAfter=2,
        keepWithNext=True,
    )
    body_style = ParagraphStyle(
        "Body",
        parent=styles["Normal"],
        fontSize=9.5,
        leading=13,
        textColor=colors.black,
        spaceAfter=4,
    )
    bullet_style = ParagraphStyle(
        "BulletItem",
        parent=body_style,
        leftIndent=14,
        bulletIndent=4,
        spaceAfter=3,
    )

    story = []

    # Cover Header
    story.append(Paragraph("CAPSTONE PROJECT REPORT — CYBER SECURITY", subtitle_style))
    story.append(
        Paragraph(
            "CipherBreak Lab: Educational Brute-Force Attack Simulator &amp; Password Resilience Platform",
            title_style,
        )
    )
    story.append(
        Paragraph(
            "<b>Author:</b> Arman &nbsp;|&nbsp; "
            "<b>Topic:</b> Ethical Hacking Awareness &nbsp;|&nbsp; "
            "<b>GitHub:</b> https://github.com/arman0524/CipherBreak-Lab",
            subtitle_style,
        )
    )
    story.append(Spacer(1, 2))

    # 1. Selected Problem Statement and Reason for Selection
    story.append(Paragraph("1. Selected Problem Statement and Reason for Selection", h1_style))
    story.append(
        Paragraph(
            "&bull; <b>Which Problem Statement Was Selected:</b> <i>Ethical Hacking Awareness — "
            "Users are unaware of how brute force attacks can break weak passwords</i> "
            "(Solution: A brute force attack simulation tool for educational purposes).",
            bullet_style,
        )
    )
    story.append(
        Paragraph(
            "&bull; <b>What the Problem Statement Focuses On:</b> It focuses on demonstrating the mechanics "
            "and speed of automated credential-guessing attacks (Dictionary, Hybrid leetspeak/suffix, and Incremental charset enumeration) "
            "against weak passwords, contrasted with defensive controls such as salted adaptive hashing (<i>bcrypt</i>) and login rate-limiting.",
            bullet_style,
        )
    )
    story.append(
        Paragraph(
            "&bull; <b>Why This Issue Is Important:</b> In real-world cybersecurity incidents, credential compromise and brute-force/credential-stuffing "
            "attacks remain top initial-access vectors. Most users continue choosing predictable passwords like <i>admin123</i> or <i>P@ssw0rd2025</i> "
            "because they have never seen how quickly an automated script tests thousands of combinations against fast hashes. "
            "Making this threat visible inside a safe, isolated sandbox directly improves security hygiene.",
            bullet_style,
        )
    )

    # 2. Problem Statement Clearly Explained
    story.append(Paragraph("2. Problem Statement — Detailed Analysis", h1_style))
    ps_items = [
        (
            "What is the problem?",
            "Users repeatedly create short, dictionary-based, or predictably mutated passwords (e.g., capitalizing the first letter and appending '123' or a year), while many web applications still lack login rate-limiting or store credentials using fast, unsalted hashes (MD5/SHA-256).",
        ),
        (
            "Where does this problem exist?",
            "This vulnerability exists across college/university portals, Learning Management Systems (LMS), small-business admin panels, self-hosted web apps, and consumer accounts where password complexity rules are superficial and brute-force throttling is disabled.",
        ),
        (
            "Who is affected?",
            "Students, everyday internet users, educators, system administrators, and organizations whose accounts, personal records, and internal portals rely solely on password-based authentication.",
        ),
        (
            "Why is it serious?",
            "Modern CPUs can test hundreds of thousands of SHA-256/MD5 candidates per second (and GPU rigs can test billions per second). A weak password like <i>admin123</i> is cracked in under 1 millisecond (274 attempts in our lab test), and hybrid mutations like <i>P@ssw0rd2025</i> fall in milliseconds.",
        ),
        (
            "What could happen if it is not solved?",
            "Attackers gain unauthorized account access, leading to identity theft, grade/financial record tampering, leakage of sensitive institutional databases, credential-stuffing across reused accounts, and ransomware entry into organizational networks.",
        ),
    ]
    for q, ans in ps_items:
        story.append(Paragraph(f"&bull; <b>{q}</b> {ans}", bullet_style))

    # 3. Proposed Solution
    story.append(Paragraph("3. Proposed Solution", h1_style))
    story.append(
        Paragraph(
            "&bull; <b>What the Project Is:</b> <b>CipherBreak Lab</b> is an interactive, full-stack educational cybersecurity web application "
            "designed to simulate brute-force attacks safely inside an isolated local hash-verification sandbox. It never targets external websites, networks, or real user accounts.",
            bullet_style,
        )
    )
    story.append(
        Paragraph(
            "&bull; <b>How the System Works:</b> A participant configures a sandboxed target password, selects an attack strategy (<i>Dictionary</i>, <i>Hybrid</i>, or <i>Incremental</i>), "
            "chooses a target hash algorithm (<i>MD5</i>, <i>SHA-256</i>, or <i>bcrypt</i>), and optionally enables <i>Rate Limiting &amp; Account Lockout (5 attempts)</i>. "
            "The FastAPI backend hashes the target in memory, executes the attack generator, records attempts/sec and elapsed time, computes entropy bits and crack-time estimates, and persists the audit log to SQLite.",
            bullet_style,
        )
    )
    story.append(
        Paragraph(
            "&bull; <b>How It Helps Solve the Problem:</b> By letting users watch weak passwords break in milliseconds and immediately test how rate-limiting locks out the attacker or how <i>bcrypt</i> slashes cracking throughput from ~640,000+ hashes/sec down to ~72 hashes/sec, the platform turns abstract password advice into concrete, memorable proof.",
            bullet_style,
        )
    )
    story.append(
        Paragraph(
            "&bull; <b>Who Will Use the Application:</b> <b>Students</b> learning ethical hacking and password hygiene, <b>Educators</b> demonstrating brute-force mechanics in cybersecurity labs, and <b>Security Analysts / Developers</b> benchmarking hashing algorithms.",
            bullet_style,
        )
    )

    # 4. Project Features
    story.append(Paragraph("4. Project Features", h1_style))
    features = [
        (
            "User Registration (bcrypt Encrypted)",
            "Allows Students, Educators, and Security Analysts to register lab profiles via a dedicated form. Passwords are salted and hashed with bcrypt before SQLite insertion, ensuring zero plaintext storage while displaying hash previews and entropy scores.",
        ),
        (
            "Data Dashboard & Analytics",
            "Provides real-time KPI cards (Total Simulations, Passwords Cracked, Defended/Blocked, Average Entropy) alongside live SQLite-aggregated horizontal bar charts breaking down simulations by attack strategy and hash algorithm.",
        ),
        (
            "Backend Encryption & Hash Cost Benchmark",
            "Compares MD5, SHA-256, and salted bcrypt side-by-side on live hardware, proving why fast integrity hashes fail for password storage while adaptive salted hashing protects against offline brute-force rigs.",
        ),
        (
            "Isolated Brute-Force Simulation Engine",
            "Executes Dictionary, Hybrid (leetspeak + year/symbol suffixes), and Incremental charset attacks inside a local sandbox with live attempt traces, throughput metrics (attempts/sec), and a toggleable 5-attempt lockout defense.",
        ),
        (
            "Resource Recommendation & Entropy Analyzer",
            "Calculates character-pool size, effective entropy bits, common-wordlist exposure, and estimated crack times across online and GPU scenarios, generating actionable password-hardening recommendations.",
        ),
    ]
    for fname, fdesc in features:
        story.append(Paragraph(f"&bull; <b>{fname}:</b> {fdesc}", bullet_style))

    # 5. Technology Stack
    story.append(Paragraph("5. Technology Stack", h1_style))
    cell_style = ParagraphStyle(
        "TableCell",
        parent=body_style,
        fontSize=8.8,
        leading=11.5,
        textColor=colors.black,
        spaceAfter=0,
    )
    cell_header_style = ParagraphStyle(
        "TableHeader",
        parent=cell_style,
        fontName="Helvetica-Bold",
    )
    raw_tech_rows = [
        ["Layer", "Technologies Used", "Role in CipherBreak Lab"],
        ["Backend Framework", "Python 3.12, FastAPI, Uvicorn, Pydantic v2", "REST API, request validation, simulation & analysis endpoints"],
        ["Cryptography & Security", "bcrypt 4.2.1, hashlib (MD5, SHA-256)", "Salted password hashing, live cost benchmarking, sandbox checks"],
        ["Database", "SQLite (cipherbreak.db)", "Persistent storage for simulation_runs audit logs and learners"],
        ["Frontend Interface", "HTML5, CSS3, Vanilla JavaScript", "Dark-mode Cyber Lab UI, live telemetry, SQLite data tables"],
        ["Testing & Reporting", "pytest, httpx TestClient, ReportLab", "9 automated unit/integration tests & PDF report generation"],
    ]
    tech_data = [
        [Paragraph(col, cell_header_style if r_idx == 0 else cell_style) for col in row]
        for r_idx, row in enumerate(raw_tech_rows)
    ]
    tech_table = Table(tech_data, colWidths=[1.5 * inch, 2.4 * inch, 3.1 * inch])
    tech_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e2e8f0")),
                ("TEXTCOLOR", (0, 0), (-1, -1), colors.black),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 8.8),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.black),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("PADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    story.append(tech_table)

    # 6. Project Screenshots (Proof of Work)
    sec6_header = [
        Paragraph("6. Project Screenshots (Proof of Work)", h1_style),
        Paragraph(
            "All screenshots below were captured from the live running application at <i>http://127.0.0.1:8000</i>. "
            "Additionally, all <b>9/9 automated pytest unit and API integration tests</b> pass (<i>0.94s</i>).",
            body_style,
        ),
    ]

    screenshots = [
        (
            "6.1 Homepage & Attack Simulator Interface",
            SCREENSHOTS_DIR / "01_homepage_simulator.png",
            "Demonstrates the live KPI dashboard, simulation setup, CRACKED outcome for 'admin123' (274 attempts in 0.61 ms at 452,742.89 attempts/s), attempt trace log, and SQLite-aggregated analytics.",
        ),
        (
            "6.2 Key Features: Password Entropy Analyzer & Hash Cost Benchmark",
            SCREENSHOTS_DIR / "02_analyzer_hash_lab.png",
            "Shows real-time password scoring (98/100, 78.84 bits for 'Welcome2025!'), crack-time estimates across 4 attack scenarios, and live MD5 (~640k/s) vs. SHA-256 (~595k/s) vs. bcrypt (~72/s) benchmark results.",
        ),
        (
            "6.3 Backend Data: SQLite Learners Table & Persisted Audit Logs",
            SCREENSHOTS_DIR / "03_backend_data_sqlite.png",
            "Displays bcrypt-encrypted learner registration records (no plaintext stored) and persisted simulation audit logs queried directly from the SQLite backend.",
        ),
    ]

    for idx, (caption, img_path, desc) in enumerate(screenshots):
        block = sec6_header if idx == 0 else []
        block.extend([
            Paragraph(caption, h2_style),
            Paragraph(desc, body_style),
        ])
        if img_path.exists():
            img = Image(str(img_path), width=6.4 * inch, height=3.25 * inch, kind="proportional")
            block.append(img)
        block.append(Spacer(1, 4))
        story.append(KeepTogether(block))

    # 7. Open Source Repository
    story.append(Paragraph("7. Open Source Repository", h1_style))
    story.append(
        Paragraph(
            "The complete source code, automated test suite, README documentation, live screenshots, and PDF generator are hosted on GitHub:",
            body_style,
        )
    )
    story.append(
        Paragraph(
            "<b>GitHub Repository Link:</b> "
            "<u>https://github.com/arman0524/CipherBreak-Lab</u>",
            body_style,
        )
    )

    # 8. Future Scope
    story.append(Paragraph("8. Future Scope", h1_style))
    future_items = [
        "<b>Advanced Hashing &amp; GPU Modeling:</b> Add <i>Argon2id</i> and <i>PBKDF2-HMAC-SHA512</i> benchmarks alongside distributed GPU/ASIC cluster crack-time modeling.",
        "<b>Multi-Factor Authentication (MFA) Labs:</b> Add interactive TOTP and FIDO2/WebAuthn modules demonstrating how MFA prevents account takeover even when passwords are compromised.",
        "<b>Mobile Companion Application:</b> Build a cross-platform mobile app (Flutter/React Native) for quick password hygiene audits and interactive cybersecurity quizzes.",
        "<b>Classroom &amp; LMS Integration:</b> Support instructor-led challenge rooms, CSV audit exports, and role-based scoreboards for cybersecurity workshops.",
    ]
    for item in future_items:
        story.append(Paragraph(f"&bull; {item}", bullet_style))

    doc.build(story)
    return OUTPUT_PDF


if __name__ == "__main__":
    pdf_path = build_pdf()
    print(f"Generated PDF: {pdf_path}")
