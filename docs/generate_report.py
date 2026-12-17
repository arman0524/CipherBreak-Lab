"""Generate the complete Capstone Project PDF report using ReportLab."""

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    Image,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

BASE_DIR = Path(__file__).resolve().parent.parent
SCREENSHOTS_DIR = BASE_DIR / "docs" / "screenshots"
OUTPUT_PDF = BASE_DIR / "docs" / "CS_CipherBreakLab_YourName.pdf"


def build_pdf() -> Path:
    doc = SimpleDocTemplate(
        str(OUTPUT_PDF),
        pagesize=A4,
        rightMargin=50,
        leftMargin=50,
        topMargin=50,
        bottomMargin=50,
        title="CS_CipherBreakLab_YourName",
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "DocTitle",
        parent=styles["Title"],
        fontSize=22,
        leading=26,
        textColor=colors.HexColor("#0f172a"),
        spaceAfter=6,
    )
    subtitle_style = ParagraphStyle(
        "DocSubtitle",
        parent=styles["Normal"],
        fontSize=11,
        leading=15,
        textColor=colors.HexColor("#475569"),
        spaceAfter=16,
    )
    h1_style = ParagraphStyle(
        "H1",
        parent=styles["Heading1"],
        fontSize=14,
        leading=18,
        textColor=colors.HexColor("#0369a1"),
        spaceBefore=14,
        spaceAfter=6,
    )
    h2_style = ParagraphStyle(
        "H2",
        parent=styles["Heading2"],
        fontSize=11.5,
        leading=15,
        textColor=colors.HexColor("#1e293b"),
        spaceBefore=8,
        spaceAfter=4,
    )
    body_style = ParagraphStyle(
        "Body",
        parent=styles["Normal"],
        fontSize=10,
        leading=14.5,
        textColor=colors.HexColor("#1e293b"),
        spaceAfter=6,
    )
    bullet_style = ParagraphStyle(
        "BulletItem",
        parent=body_style,
        leftIndent=16,
        bulletIndent=6,
        spaceAfter=4,
    )

    story = []

    # Title Banner
    story.append(Paragraph("Cyber Security Capstone Project Report", subtitle_style))
    story.append(Paragraph("CipherBreak Lab: Educational Brute-Force Attack Simulator &amp; Password Resilience Platform", title_style))
    story.append(
        Paragraph(
            "<b>Track:</b> Cyber Security (Ethical Hacking Awareness) &nbsp;|&nbsp; "
            "<b>Submission File:</b> CS _ CipherBreakLab _ YourName.pdf",
            subtitle_style,
        )
    )
    story.append(Spacer(1, 8))

    # 1. Selected Problem Statement and Reason for Selection
    story.append(Paragraph("1. Selected Problem Statement and Reason for Selection", h1_style))
    story.append(
        Paragraph(
            "<b>Selected Problem Statement:</b> <i>Ethical Hacking Awareness — Users are unaware of how brute-force attacks can break weak passwords.</i> "
            "<b>Proposed Tool:</b> A brute-force attack simulation tool for educational purposes.",
            body_style,
        )
    )
    story.append(
        Paragraph(
            "<b>Focus Area:</b> This project focuses on bridging the gap between abstract password advice (such as 'use a strong password') "
            "and the concrete mechanics of automated credential attacks—specifically Dictionary, Hybrid (leetspeak and suffix mutation), and Incremental charset brute-force attacks.",
            body_style,
        )
    )
    story.append(
        Paragraph(
            "<b>Why This Issue Is Important:</b> Compromised credentials remain one of the leading initial-access vectors in real-world data breaches. "
            "Most end-users reuse predictable patterns (e.g., <i>admin123</i>, <i>P@ssw0rd2025</i>) because they cannot visualize how fast modern CPUs and GPUs test millions of candidates per second. "
            "An interactive, strictly isolated educational simulator makes this risk tangible and teaches both offensive awareness and defensive engineering (bcrypt salting + rate-limiting).",
            body_style,
        )
    )

    # 2. Problem Statement Clearly Explained
    story.append(Paragraph("2. Problem Statement — Detailed Analysis", h1_style))
    ps_points = [
        ("<b>What is the problem?</b>", "Users routinely select short, dictionary-based, or predictably mutated passwords and assume they are safe, while legacy or poorly configured applications store passwords using fast unsalted hashes (MD5/SHA-256) without login rate limiting."),
        ("<b>Where does this problem exist?</b>", "Across campus portals, learning management systems (LMS), small-business web apps, employee dashboards, and personal accounts where password policies and server-side throttling are weak or absent."),
        ("<b>Who is affected?</b>", "Students, everyday internet users, educational institutions, and organizations whose accounts, personal data, and internal networks are exposed to credential-stuffing and brute-force compromises."),
        ("<b>Why is it serious?</b>", "Automated tools can test hundreds of thousands of dictionary/hybrid combinations per second against fast hashes (and billions per second on offline GPU rigs), turning a seemingly 'clever' password like <i>P@ssw0rd2025</i> into a sub-second compromise."),
        ("<b>What happens if not solved?</b>", "Unmitigated weak passwords lead to unauthorized account takeover, identity theft, academic/financial data leaks, lateral movement inside organizational networks, and ransomware deployment."),
    ]
    for label, text in ps_points:
        story.append(Paragraph(f"&bull; {label} {text}", bullet_style))

    # 3. Proposed Solution
    story.append(Paragraph("3. Proposed Solution", h1_style))
    story.append(
        Paragraph(
            "<b>What the Project Is:</b> <b>CipherBreak Lab</b> is a full-stack, ethical cybersecurity simulation web application. "
            "All attack simulations execute strictly inside an isolated local hash-verification sandbox—never targeting external servers or third-party accounts.",
            body_style,
        )
    )
    story.append(
        Paragraph(
            "<b>How the System Works:</b> A user enters a sample password, chooses an attack strategy (<i>Dictionary</i>, <i>Hybrid</i>, or <i>Incremental</i>), "
            "selects a target hashing algorithm (<i>MD5</i>, <i>SHA-256</i>, or <i>bcrypt</i>), and optionally toggles a server-side defense (<i>Rate Limit &amp; Account Lockout after 5 failed attempts</i>). "
            "The FastAPI backend hashes the target in memory, runs the candidate generator, measures attempts/sec and elapsed milliseconds, computes Shannon/keyspace entropy, and persists the audit log to SQLite.",
            body_style,
        )
    )
    story.append(
        Paragraph(
            "<b>How It Solves the Problem &amp; Target Users:</b> By letting learners observe weak passwords crack in milliseconds and immediately see how rate-limiting locks out attackers or how <i>bcrypt</i> slows brute-force throughput by orders of magnitude, "
            "the platform builds practical security intuition. It is designed for <b>Students</b>, <b>Cybersecurity Educators</b>, and <b>Junior Security Analysts</b>.",
            body_style,
        )
    )

    # 4. Project Features
    story.append(Paragraph("4. Project Features", h1_style))
    features = [
        ("<b>Isolated Brute-Force Simulation Engine:</b>", "Simulates Dictionary, Hybrid (leetspeak + year/symbol suffixes), and Incremental charset attacks inside a safe local sandbox with live attempt traces and speed telemetry."),
        ("<b>Data Dashboard &amp; Analytics:</b>", "Displays real-time KPI cards (Total Simulations, Cracked vs. Defended counts, Average Entropy) and live SQLite-aggregated breakdowns by attack mode and hash algorithm."),
        ("<b>User Registration &amp; Backend Encryption:</b>", "Allows learners to register profiles (Student, Educator, Security Analyst) where passwords are salted and hashed with <i>bcrypt</i> before insertion—zero plaintext credentials are stored."),
        ("<b>Password Resilience &amp; Hash Benchmark Lab:</b>", "Calculates entropy bits, charset diversity, and estimated offline GPU crack times, alongside a live benchmark comparing MD5, SHA-256, and bcrypt hashing cost."),
        ("<b>Resource Recommendation Engine:</b>", "Automatically diagnoses weaknesses (e.g., common-wordlist match, insufficient length, missing symbols) and provides tailored hardening recommendations."),
    ]
    for title, desc in features:
        story.append(Paragraph(f"&bull; {title} {desc}", bullet_style))

    # 5. Technology Stack
    story.append(Paragraph("5. Technology Stack", h1_style))
    tech_data = [
        ["Layer", "Technologies Used", "Purpose"],
        ["Backend & API", "Python 3.12, FastAPI, Uvicorn, Pydantic v2", "REST API, simulation engine, entropy analyzer"],
        ["Security & Hashing", "bcrypt, hashlib (MD5, SHA-256)", "Password hashing, cost benchmarking, sandbox verification"],
        ["Database", "SQLite (cipherbreak.db)", "Persistent simulation audit logs and learner profiles"],
        ["Frontend", "HTML5, CSS3, Vanilla JavaScript", "Interactive dark-mode Cyber Lab UI & live analytics"],
        ["Testing & Docs", "pytest, httpx TestClient, ReportLab", "Automated unit/integration tests & PDF report generation"],
    ]
    tech_table = Table(tech_data, colWidths=[1.3 * inch, 2.3 * inch, 2.9 * inch])
    tech_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0f172a")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("PADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    story.append(tech_table)

    # 6. Project Screenshots (Proof of Work)
    story.append(PageBreak())
    story.append(Paragraph("6. Project Screenshots (Proof of Work)", h1_style))

    screenshots = [
        (
            "6.1 Homepage & Live Brute-Force Simulation Interface",
            SCREENSHOTS_DIR / "01_homepage_simulator.png",
            "Shows the KPI dashboard, simulation configuration form, live CRACKED outcome for 'admin123' (274 attempts in 0.61 ms), attempt trace, and SQLite mode analytics.",
        ),
        (
            "6.2 Key Features: Password Entropy Analyzer & Hash Cost Benchmark",
            SCREENSHOTS_DIR / "02_analyzer_hash_lab.png",
            "Demonstrates real-time entropy scoring (78.84 bits), crack-time estimation across online/GPU scenarios, and live MD5 vs. SHA-256 vs. bcrypt throughput comparison.",
        ),
        (
            "6.3 Backend Data: SQLite Learners Table & Persisted Audit Logs",
            SCREENSHOTS_DIR / "03_backend_data_sqlite.png",
            "Displays bcrypt-hashed learner registration records (no plaintext stored) and persisted simulation audit logs retrieved directly from SQLite.",
        ),
    ]

    for caption, img_path, desc in screenshots:
        story.append(Paragraph(caption, h2_style))
        story.append(Paragraph(desc, body_style))
        if img_path.exists():
            img = Image(str(img_path), width=6.4 * inch, height=4.1 * inch, kind="proportional")
            story.append(img)
        story.append(Spacer(1, 10))

    # 7. Open Source Repository
    story.append(Paragraph("7. Open Source Repository", h1_style))
    story.append(
        Paragraph(
            "The complete source code, automated test suite (9/9 passing), README documentation, and report generator are version-controlled in Git and ready for GitHub hosting:",
            body_style,
        )
    )
    story.append(
        Paragraph(
            "<b>GitHub Repository Link:</b> <font color='#0369a1'><u>https://github.com/&lt;your-github-username&gt;/cipherbreak-lab</u></font> "
            "<i>(Update with your pushed GitHub URL before final portal upload.)</i>",
            body_style,
        )
    )

    # 8. Future Scope
    story.append(Paragraph("8. Future Scope", h1_style))
    future_items = [
        "Add <b>Argon2id</b> and <b>PBKDF2-HMAC-SHA512</b> benchmarks alongside GPU/ASIC cluster crack-time modeling.",
        "Integrate a <b>Multi-Factor Authentication (MFA / TOTP)</b> lab module showing how 2FA stops brute-force attacks even when a password is leaked.",
        "Build a <b>Mobile Companion App</b> (Flutter/React Native) for quick password hygiene checks and classroom quizzes.",
        "Add <b>LMS / Classroom Mode</b> with CSV export and instructor-led challenge sets.",
    ]
    for item in future_items:
        story.append(Paragraph(f"&bull; {item}", bullet_style))

    doc.build(story)
    return OUTPUT_PDF


if __name__ == "__main__":
    pdf_path = build_pdf()
    print(f"Generated PDF: {pdf_path}")
