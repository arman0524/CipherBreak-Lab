const API = "";

function esc(str) {
  const div = document.createElement("div");
  div.textContent = String(str ?? "");
  return div.innerHTML;
}

// Tab switching
document.querySelectorAll(".tab-btn").forEach((btn) => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".tab-btn").forEach((b) => b.classList.remove("active"));
    document.querySelectorAll(".tab-panel").forEach((p) => p.classList.remove("active"));
    btn.classList.add("active");
    document.getElementById(`tab-${btn.dataset.tab}`).classList.add("active");
  });
});

// Preset password chips
document.querySelectorAll(".chip").forEach((chip) => {
  chip.addEventListener("click", () => {
    document.getElementById("sim-password").value = chip.dataset.pw;
  });
});

async function loadStatsAndAnalytics() {
  const res = await fetch(`${API}/api/stats`);
  const stats = await res.json();

  document.getElementById("stat-total").textContent = stats.total_simulations;
  document.getElementById("stat-cracked").textContent = stats.cracked_count;
  document.getElementById("stat-defended").textContent = stats.defended_count;
  document.getElementById("stat-entropy").textContent = `${stats.avg_entropy_bits} bits`;
  document.getElementById("stat-learners").textContent = stats.registered_learners;

  const container = document.getElementById("analytics-bars");
  const total = Math.max(1, stats.total_simulations);

  const renderGroup = (title, obj) => {
    const entries = Object.entries(obj);
    if (!entries.length) return `<div><p class="muted-text">No data yet</p></div>`;
    return `
      <div>
        <h3 style="font-size:0.9rem;margin-bottom:10px;color:var(--muted)">${esc(title)}</h3>
        ${entries
          .map(([k, v]) => {
            const pct = Math.round((v / total) * 100);
            return `
              <div class="bar-row">
                <div class="bar-label"><span>${esc(k.toUpperCase())}</span><span>${v} (${pct}%)</span></div>
                <div class="bar-track"><div class="bar-fill" style="width:${pct}%"></div></div>
              </div>`;
          })
          .join("")}
      </div>`;
  };

  container.innerHTML =
    renderGroup("Simulations by Attack Strategy", stats.mode_breakdown) +
    renderGroup("Simulations by Hash Algorithm", stats.algorithm_breakdown);
}

// Run simulation
document.getElementById("sim-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const badge = document.getElementById("sim-status-badge");
  const box = document.getElementById("sim-result-box");
  badge.className = "badge";
  badge.textContent = "Running...";

  const payload = {
    target_label: document.getElementById("sim-label").value.trim(),
    password: document.getElementById("sim-password").value,
    attack_mode: document.getElementById("sim-mode").value,
    hash_algorithm: document.getElementById("sim-algo").value,
    rate_limit_enabled: document.getElementById("sim-ratelimit").checked,
    max_attempts: Number(document.getElementById("sim-max").value) || 25000,
  };

  try {
    const res = await fetch(`${API}/api/simulate`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await res.json();

    if (data.cracked) {
      badge.className = "badge danger";
      badge.textContent = "CRACKED";
    } else if (data.blocked_by_defense) {
      badge.className = "badge success";
      badge.textContent = "BLOCKED BY DEFENSE";
    } else {
      badge.className = "badge success";
      badge.textContent = "RESISTED ATTACK";
    }

    box.className = "";
    box.innerHTML = `
      <div class="metric-grid">
        <div class="mini-metric"><span>Attempts</span><strong>${data.attempts.toLocaleString()}</strong></div>
        <div class="mini-metric"><span>Elapsed Time</span><strong>${data.elapsed_ms} ms</strong></div>
        <div class="mini-metric"><span>Attack Speed</span><strong>${data.attempts_per_sec.toLocaleString()} /s</strong></div>
        <div class="mini-metric"><span>Entropy</span><strong>${data.entropy_bits} bits</strong></div>
        <div class="mini-metric"><span>Strength</span><strong>${esc(data.strength_label)}</strong></div>
        <div class="mini-metric"><span>GPU Crack Est.</span><strong>${esc(data.estimated_offline_crack_time)}</strong></div>
      </div>
      <div class="muted-text">Target Hash (${esc(data.hash_algorithm.toUpperCase())}): <code>${esc(data.target_hash_preview)}</code></div>
      ${
        data.cracked
          ? `<div style="margin-top:8px;color:#fb7185;font-weight:700;">Recovered Password: <code>${esc(data.matched_password)}</code></div>`
          : data.blocked_by_defense
          ? `<div style="margin-top:8px;color:#34d399;font-weight:700;">Account locked after 5 failed attempts — brute force neutralized!</div>`
          : `<div style="margin-top:8px;color:#34d399;font-weight:700;">Password survived ${data.attempts.toLocaleString()} attempts.</div>`
      }
      <div class="trace-box">
        ${data.sample_attempts
          .map(
            (s) =>
              `<div class="trace-line ${s.matched ? "hit" : ""}">#${s.attempt_no}: tried "${esc(s.candidate)}" -> ${s.matched ? "MATCH!" : "miss"}</div>`
          )
          .join("")}
      </div>
      <ul class="rec-list">
        ${data.recommendations.map((r) => `<li>${esc(r)}</li>`).join("")}
      </ul>
    `;

    await Promise.all([loadStatsAndAnalytics(), loadLogs()]);
  } catch (err) {
    badge.className = "badge danger";
    badge.textContent = "Error";
    box.innerHTML = `<p style="color:#fb7185">Simulation failed: ${esc(err.message)}</p>`;
  }
});

// Password Analyzer
async function runAnalyze() {
  const pw = document.getElementById("analyze-input").value;
  if (!pw) return;
  const res = await fetch(`${API}/api/analyze`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ password: pw }),
  });
  const d = await res.json();
  const color =
    d.score_100 >= 75 ? "#10b981" : d.score_100 >= 45 ? "#f59e0b" : "#f43f5e";

  document.getElementById("analyze-output").innerHTML = `
    <div style="display:flex;justify-content:space-between;align-items:center;">
      <strong>${esc(d.strength_label)}</strong>
      <span>${d.score_100} / 100 (${d.entropy_bits} bits)</span>
    </div>
    <div class="meter-bar">
      <div class="meter-fill" style="width:${d.score_100}%;background:${color};"></div>
    </div>
    <div class="metric-grid" style="margin-top:12px;">
      <div class="mini-metric"><span>Length</span><strong>${d.length} chars</strong></div>
      <div class="mini-metric"><span>Charset Pool</span><strong>${d.charset_size}</strong></div>
      <div class="mini-metric"><span>Common List</span><strong>${d.in_common_wordlist ? "YES (Risk!)" : "No"}</strong></div>
    </div>
    <table class="data-table">
      <thead><tr><th>Attack Scenario</th><th>Estimated Crack Time</th></tr></thead>
      <tbody>
        ${Object.entries(d.crack_times)
          .map(([k, v]) => `<tr><td>${esc(k)}</td><td><strong>${esc(v)}</strong></td></tr>`)
          .join("")}
      </tbody>
    </table>
    <ul class="rec-list">${d.recommendations.map((r) => `<li>${esc(r)}</li>`).join("")}</ul>
  `;
}

document.getElementById("analyze-btn").addEventListener("click", runAnalyze);

// Hash Benchmark
async function runBenchmark() {
  const out = document.getElementById("benchmark-output");
  out.innerHTML = `<p class="muted-text">Benchmarking MD5, SHA-256, and bcrypt...</p>`;
  const res = await fetch(`${API}/api/benchmark`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ sample_password: "P@ssw0rd2025", iterations: 40 }),
  });
  const items = await res.json();
  out.innerHTML = `
    <table class="data-table">
      <thead>
        <tr>
          <th>Algorithm</th>
          <th>Speed (hashes/s)</th>
          <th>Avg Time</th>
          <th>Rating</th>
        </tr>
      </thead>
      <tbody>
        ${items
          .map(
            (i) => `
          <tr>
            <td><strong>${esc(i.algorithm)}</strong><br><span class="muted-text">${esc(i.notes)}</span></td>
            <td>${i.hashes_per_sec.toLocaleString()}</td>
            <td>${i.avg_ms_per_hash} ms</td>
            <td>${esc(i.security_rating)}</td>
          </tr>`
          )
          .join("")}
      </tbody>
    </table>
  `;
}

document.getElementById("benchmark-btn").addEventListener("click", runBenchmark);

// Learner Registration & Backend Data
async function loadLearners() {
  const res = await fetch(`${API}/api/learners`);
  const rows = await res.json();
  document.getElementById("learners-tbody").innerHTML = rows
    .map(
      (r) => `
      <tr>
        <td>#${r.id}</td>
        <td><strong>${esc(r.username)}</strong></td>
        <td>${esc(r.role)}</td>
        <td><code>${esc(r.password_hash_preview)}</code></td>
        <td>${r.entropy_bits} bits</td>
      </tr>`
    )
    .join("");
}

async function loadLogs() {
  const res = await fetch(`${API}/api/simulations?limit=15`);
  const rows = await res.json();
  document.getElementById("logs-tbody").innerHTML = rows
    .map((r) => {
      const outcome = r.cracked
        ? `<span class="badge danger">Cracked</span>`
        : r.blocked_by_defense
        ? `<span class="badge success">Locked Out</span>`
        : `<span class="badge success">Survived</span>`;
      return `
        <tr>
          <td>#${r.run_id}</td>
          <td>${esc(r.target_label)}</td>
          <td>${esc(r.attack_mode)}</td>
          <td>${esc(r.hash_algorithm.toUpperCase())}</td>
          <td>${r.rate_limit_enabled ? "Rate Limit ON" : "None"}</td>
          <td>${outcome}</td>
          <td>${r.attempts.toLocaleString()}</td>
          <td>${r.attempts_per_sec.toLocaleString()}</td>
          <td>${r.entropy_bits} b</td>
          <td>${esc(r.created_at)}</td>
        </tr>`;
    })
    .join("");
}

document.getElementById("learner-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const msg = document.getElementById("learner-msg");
  const payload = {
    username: document.getElementById("learner-user").value.trim(),
    role: document.getElementById("learner-role").value,
    password: document.getElementById("learner-pass").value,
  };
  const res = await fetch(`${API}/api/learners`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (res.ok) {
    const data = await res.json();
    msg.innerHTML = `<span style="color:#34d399">Registered <strong>${esc(data.username)}</strong> with bcrypt hash <code>${esc(data.password_hash_preview)}</code></span>`;
    e.target.reset();
    await Promise.all([loadLearners(), loadStatsAndAnalytics()]);
  } else {
    const err = await res.json();
    msg.innerHTML = `<span style="color:#fb7185">${esc(err.detail || "Registration failed")}</span>`;
  }
});

document.getElementById("refresh-logs-btn").addEventListener("click", loadLogs);

// Initial load & URL query deep-linking
const params = new URLSearchParams(window.location.search);
const initialTab = params.get("tab");
if (initialTab) {
  const targetBtn = document.querySelector(`.tab-btn[data-tab="${initialTab}"]`);
  if (targetBtn) targetBtn.click();
}

loadStatsAndAnalytics();
loadLearners();
loadLogs();
runAnalyze();
runBenchmark();

if (params.get("autorun") === "1") {
  setTimeout(() => {
    document.getElementById("sim-form").requestSubmit();
  }, 400);
}
