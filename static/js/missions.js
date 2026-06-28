/* =========================================================
   CyberShield — Mission Engine
   Drives the entire "Investigate" experience for one mission:
     1) Evidence Analysis (click suspicious clue-spans in emails/
        sms/websites/etc.)
     2) Suspect Profile reveal
     3) Quiz (one question at a time, instant feedback)
     4) Submit to server for authoritative grading -> Results screen
   ========================================================= */

const MissionEngine = (function () {
  let mission = null;
  let evidenceClicks = {};
  let quizAnswers = [];
  let quizLocked = [];      // whether question i has been answered/checked
  let currentEvidenceId = null;
  let currentQuizIndex = 0;
  let startTime = 0;
  let phase = "evidence";   // evidence -> suspect -> quiz -> result
  let submitUrl = "";
  let stopStopwatch = null;

  const root = () => document.getElementById("mission-root");

  function init(missionData, submitEndpoint) {
    mission = missionData;
    submitUrl = submitEndpoint;
    startTime = Date.now();
    evidenceClicks = {};
    mission.evidence.forEach((e) => (evidenceClicks[e.id] = new Set()));
    quizAnswers = new Array(mission.quiz.length).fill(-1);
    quizLocked = new Array(mission.quiz.length).fill(false);
    currentEvidenceId = mission.evidence.length ? mission.evidence[0].id : null;
    currentQuizIndex = 0;
    phase = "evidence";
    render();
  }

  function elapsedSeconds() {
    return Math.round((Date.now() - startTime) / 1000);
  }

  function renderPhaseIndicator() {
    const phases = ["evidence", "suspect", "quiz", "result"];
    const labels = { evidence: "Evidence", suspect: "Suspect", quiz: "Quiz", result: "Report" };
    const idx = phases.indexOf(phase);
    let html = '<div class="step-indicator">';
    phases.forEach((p, i) => {
      const cls = i < idx ? "complete" : i === idx ? "active" : "";
      html += `<div class="step-dot ${cls}" title="${labels[p]}"></div>`;
      if (i < phases.length - 1) html += '<div class="step-line"></div>';
    });
    html += "</div>";
    html += `<div class="flex-between mb-16"><span class="muted mono" style="font-size:0.78rem;">PHASE: ${labels[phase].toUpperCase()}</span>
              <span class="timer-chip" id="mission-timer">⏱ 00:00</span></div>`;
    return html;
  }

  
  // ---------------- EVIDENCE PHASE ----------------

  function renderEvidencePhase() {
    const tabs = mission.evidence
      .map((e) => {
        const active = e.id === currentEvidenceId ? "active" : "";
        const done = evidenceClicks[e.id].size > 0 ? "done" : "";
        return `<button class="evidence-tab ${active} ${done}" data-evidence-tab="${e.id}">${e.icon || "🧾"} ${e.label}</button>`;
      })
      .join("");

    const evidence = mission.evidence.find((e) => e.id === currentEvidenceId);
    const fieldsHtml = renderEvidenceFields(evidence);

    return `
      <div class="card fade-in-up">
        <div class="panel-title">🔍 Analyze the Evidence</div>
        <p class="panel-subtitle">Click on any text you find suspicious. Some evidence contains decoys — read carefully!</p>
        <div class="evidence-tabs">${tabs}</div>
        <div class="evidence-pane">${fieldsHtml}</div>
        <div class="flex-between mt-16">
          <span class="muted" style="font-size:0.8rem;">${countAnalyzed()}/${mission.evidence.length} evidence items reviewed</span>
          <button class="btn btn-primary" id="to-suspect-btn">Continue to Suspect Profile ▶</button>
        </div>
      </div>`;
  }

  function countAnalyzed() {
    return Object.values(evidenceClicks).filter((s) => s.size > 0).length;
  }

  function renderEvidenceFields(evidence) {
    if (!evidence) return "";
    let html = "";
    for (const [key, value] of Object.entries(evidence.fields)) {
      const label = key.replace(/_/g, " ").toUpperCase();
      if (Array.isArray(value)) {
        html += `<div class="evidence-field"><div class="evidence-field-label">${label}</div>`;
        value.forEach((v) => (html += `<div>${v}</div>`));
        html += `</div>`;
      } else {
        html += `<div class="evidence-field"><div class="evidence-field-label">${label}</div><div>${value}</div></div>`;
      }
    }
    return html;
  }

  function bindEvidenceHandlers() {
    document.querySelectorAll("[data-evidence-tab]").forEach((btn) => {
      btn.addEventListener("click", () => {
        currentEvidenceId = btn.getAttribute("data-evidence-tab");
        render();
      });
    });

    document.querySelectorAll(".clue-span").forEach((span) => {
      span.addEventListener("click", () => toggleClue(span));
      span.addEventListener("keypress", (e) => {
        if (e.key === "Enter" || e.key === " ") toggleClue(span);
      });
    });

    const toSuspect = document.getElementById("to-suspect-btn");
    if (toSuspect) {
      toSuspect.addEventListener("click", () => {
        phase = "suspect";
        render();
      });
    }
  }

  function toggleClue(span) {
    const evId = span.getAttribute("data-evidence");
    const clueId = span.getAttribute("data-clue");
    const set = evidenceClicks[evId];
    if (set.has(clueId)) {
      set.delete(clueId);
      span.classList.remove("selected");
    } else {
      set.add(clueId);
      span.classList.add("selected");
    }
    // refresh the tab "done" markers + counter without a full re-render
    document.querySelectorAll("[data-evidence-tab]").forEach((btn) => {
      const id = btn.getAttribute("data-evidence-tab");
      btn.classList.toggle("done", evidenceClicks[id].size > 0);
    });
    const counter = document.querySelector(".evidence-pane")?.parentElement?.querySelector(".muted");
    if (counter) counter.textContent = `${countAnalyzed()}/${mission.evidence.length} evidence items reviewed`;
  }

  // ---------------- SUSPECT PHASE ----------------

  function renderSuspectPhase() {
    const s = mission.suspect || {};
    return `
      <div class="card fade-in-up">
        <div class="panel-title">🕶️ Suspect Profile</div>
        <p class="panel-subtitle">Based on the evidence trail collected by the forensics team:</p>
        <div class="card" style="background:var(--bg-deep);">
          <div class="evidence-field-label">IDENTITY</div>
          <p>${escapeHtml(s.name || "Unknown")}</p>
          <div class="evidence-field-label mt-16">METHOD USED</div>
          <p>${escapeHtml(s.method || "Unknown")}</p>
        </div>
        <div class="flex-between mt-16">
          <button class="btn btn-ghost" id="back-to-evidence-btn">◀ Re-check Evidence</button>
          <button class="btn btn-primary" id="to-quiz-btn">Continue to Knowledge Check ▶</button>
        </div>
      </div>`;
  }

  function bindSuspectHandlers() {
    document.getElementById("back-to-evidence-btn")?.addEventListener("click", () => {
      phase = "evidence";
      render();
    });
    document.getElementById("to-quiz-btn")?.addEventListener("click", () => {
      phase = "quiz";
      render();
    });
  }

  // ---------------- QUIZ PHASE ----------------

  function renderQuizPhase() {
    const q = mission.quiz[currentQuizIndex];
    const locked = quizLocked[currentQuizIndex];
    const selected = quizAnswers[currentQuizIndex];

    const optionsHtml = q.options
      .map((opt, i) => {
        let cls = "quiz-option";
        if (locked) {
          if (i === q.answer) cls += " correct";
          else if (i === selected) cls += " incorrect";
        } else if (i === selected) {
          cls += " selected";
        }
        return `<div class="${cls}" data-option="${i}">
          <input type="radio" name="quiz-opt" ${selected === i ? "checked" : ""} ${locked ? "disabled" : ""}>
          <span>${escapeHtml(opt)}</span>
        </div>`;
      })
      .join("");

    const feedback = locked
      ? `<div class="card mt-16" style="background:${selected === q.answer ? "rgba(52,211,153,0.1)" : "rgba(248,113,113,0.1)"};">
           <strong>${selected === q.answer ? "✅ Correct!" : "❌ Not quite."}</strong>
           <p class="muted mt-8" style="font-size:0.85rem;">${escapeHtml(q.explain || "")}</p>
         </div>`
      : "";

    const isLastQuestion = currentQuizIndex === mission.quiz.length - 1;
    const actionBtn = locked
      ? `<button class="btn btn-primary" id="quiz-next-btn">${isLastQuestion ? "Finish Investigation 🏁" : "Next Question ▶"}</button>`
      : `<button class="btn btn-primary" id="quiz-check-btn" ${selected === -1 ? "disabled" : ""}>Submit Answer</button>`;

    return `
      <div class="card fade-in-up">
        <div class="panel-title">🧠 Knowledge Check — Question ${currentQuizIndex + 1} of ${mission.quiz.length}</div>
        <p class="mt-16" style="font-size:1.02rem; font-weight:600;">${escapeHtml(q.q)}</p>
        <div class="mt-16">${optionsHtml}</div>
        ${feedback}
        <div class="flex-between mt-16">
          <span class="muted" style="font-size:0.8rem;">${currentQuizIndex + 1}/${mission.quiz.length} answered</span>
          ${actionBtn}
        </div>
      </div>`;
  }

  function bindQuizHandlers() {
    if (!quizLocked[currentQuizIndex]) {
      document.querySelectorAll(".quiz-option").forEach((opt) => {
        opt.addEventListener("click", () => {
          quizAnswers[currentQuizIndex] = parseInt(opt.getAttribute("data-option"), 10);
          render();
        });
      });
    }
    document.getElementById("quiz-check-btn")?.addEventListener("click", () => {
      quizLocked[currentQuizIndex] = true;
      render();
    });
    document.getElementById("quiz-next-btn")?.addEventListener("click", () => {
      if (currentQuizIndex < mission.quiz.length - 1) {
        currentQuizIndex += 1;
        render();
      } else {
        submitMission();
      }
    });
  }

  // ---------------- SUBMIT + RESULT PHASE ----------------

  function submitMission() {
    phase = "submitting";
    render();

    const payload = {
      evidence_clicks: Object.fromEntries(
        Object.entries(evidenceClicks).map(([k, v]) => [k, Array.from(v)])
      ),
      quiz_answers: quizAnswers,
      time_taken_seconds: elapsedSeconds(),
    };

    fetch(submitUrl, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    })
      .then((r) => r.json())
      .then((result) => {
        phase = "result";
        render(result);
        if (result.stars >= 2) launchConfetti();
      })
      .catch(() => {
        root().innerHTML = `<div class="card text-center"><p>⚠️ Couldn't submit your investigation. Check your connection and try again.</p>
          <button class="btn btn-primary mt-16" onclick="MissionEngine.retrySubmit()">Retry</button></div>`;
      });
  }

  function retrySubmit() {
    submitMission();
  }

  function renderSubmittingPhase() {
    return `<div class="card text-center"><div class="spin" style="font-size:2rem; display:inline-block;">🛰️</div>
      <p class="mt-16">Submitting your investigation report to HQ...</p></div>`;
  }

  function renderResultPhase(result) {
    if (!result) return "";
    const starsHtml = "★".repeat(result.stars) + "☆".repeat(3 - result.stars);
    const badgesHtml = (result.newly_awarded_achievements || [])
      .map((a) => `<div class="card pop-in" style="background:var(--bg-deep); text-align:center;">
            <div style="font-size:1.8rem;">${a.icon}</div>
            <div style="font-weight:700; margin-top:6px;">${escapeHtml(a.name)}</div>
            <div class="muted" style="font-size:0.76rem;">${escapeHtml(a.description)}</div>
          </div>`)
      .join("");

    const learning = result.learning || {};
    const preventionList = (learning.prevention || []).map((p) => `<li>${escapeHtml(p)}</li>`).join("");
    const bestPracticeList = (learning.best_practices || []).map((p) => `<li>${escapeHtml(p)}</li>`).join("");

    return `
      <div class="card text-center fade-in-up card-glow">
        <div style="font-size:2.6rem;">${result.stars === 3 ? "🏆" : result.stars >= 1 ? "🎯" : "📁"}</div>
        <h2 class="mt-8">Case ${result.stars > 0 ? "Closed" : "Report Filed"}: ${escapeHtml(result.mission_title)}</h2>
        <div class="stars" style="font-size:1.6rem;">${starsHtml}</div>

        <div class="grid grid-cols-4 stats-grid mt-24">
          <div class="card stat-tile"><div class="value">${result.overall_accuracy}%</div><div class="label">Accuracy</div></div>
          <div class="card stat-tile"><div class="value">+${result.xp_earned}</div><div class="label">XP Earned</div></div>
          <div class="card stat-tile"><div class="value">${result.evidence_found}/${result.evidence_total}</div><div class="label">Evidence Found</div></div>
          <div class="card stat-tile"><div class="value">${result.quiz_correct}/${result.quiz_total}</div><div class="label">Quiz Correct</div></div>
        </div>

        <p class="muted mt-16">New Total XP: <strong style="color:var(--cyan);">${result.new_total_xp}</strong> — Rank: <strong style="color:var(--gold);">${escapeHtml(result.new_rank)}</strong></p>
        ${result.is_fast ? '<span class="badge badge-completed">⚡ Fast Investigation Bonus</span>' : ""}
        ${result.is_perfect ? '<span class="badge badge-beginner">🌟 Perfect Investigation Bonus</span>' : ""}
      </div>

      ${badgesHtml ? `<div class="card mt-16"><div class="panel-title">🎖️ New Badges Unlocked!</div><div class="grid grid-cols-3 mt-16">${badgesHtml}</div></div>` : ""}

      <div class="card mt-16">
        <div class="panel-title">📘 Learning Summary</div>
        <p class="mt-8"><strong>What happened?</strong> ${escapeHtml(learning.what_happened || "")}</p>
        <p class="mt-8"><strong>Why did it happen?</strong> ${escapeHtml(learning.why || "")}</p>
        <p class="mt-16"><strong>How to prevent it:</strong></p>
        <ul>${preventionList}</ul>
        <p class="mt-16"><strong>Best practices:</strong></p>
        <ul>${bestPracticeList}</ul>
      </div>

      <div class="card mt-16">
        <div class="panel-title">🧾 Evidence Review</div>
        <p class="panel-subtitle">Green = correctly found · Red = missed · Gold = false positive</p>
        <div id="evidence-review-anchor"></div>
      </div>

      <div class="flex gap-16 mt-24" style="justify-content:center;">
        ${result.certificate_id ? `<a class="btn btn-gold" href="/certificates/${result.certificate_id}/download">📜 Download Certificate</a>` : ""}
        ${result.master_certificate_id ? `<a class="btn btn-gold" href="/certificates/${result.master_certificate_id}/download">🏆 Download MASTER Certificate</a>` : ""}
        <a class="btn btn-primary" href="/missions">Back to Case Files</a>
      </div>
    `;
  }

  function applyResultHighlighting(result) {
    if (!result) return;
    result.evidence_results.forEach((ev) => {
      ev.clues.forEach((c) => {
        const span = document.querySelector(`.clue-span[data-evidence="${ev.id}"][data-clue="${c.id}"]`);
        if (!span) return;
        span.classList.remove("selected");
        if (c.status === "found") span.classList.add("result-correct");
        else if (c.status === "missed") span.classList.add("result-missed");
        else if (c.status === "false_positive") span.classList.add("result-false");
      });
    });
  }

  function launchConfetti() {
    const colors = ["#22d3ee", "#fbbf24", "#34d399", "#a78bfa", "#f87171"];
    for (let i = 0; i < 36; i++) {
      const piece = document.createElement("div");
      piece.className = "confetti-piece";
      piece.style.left = Math.random() * 100 + "vw";
      piece.style.background = colors[Math.floor(Math.random() * colors.length)];
      piece.style.animationDuration = 2 + Math.random() * 1.5 + "s";
      document.body.appendChild(piece);
      setTimeout(() => piece.remove(), 4000);
    }
  }

  function escapeHtml(str) {
    const div = document.createElement("div");
    div.textContent = str == null ? "" : String(str);
    return div.innerHTML;
  }

  // ---------------- MASTER RENDER ----------------

  function render(resultData) {
    let html = "";
    if (phase !== "submitting") html += renderPhaseIndicator();

    if (phase === "evidence") html += renderEvidencePhase();
    else if (phase === "suspect") html += renderSuspectPhase();
    else if (phase === "quiz") html += renderQuizPhase();
    else if (phase === "submitting") html += renderSubmittingPhase();
    else if (phase === "result") html += renderResultPhase(resultData);

    root().innerHTML = html;

    if (phase === "evidence") bindEvidenceHandlers();
    else if (phase === "suspect") bindSuspectHandlers();
    else if (phase === "quiz") bindQuizHandlers();
    else if (phase === "result") {
      // Rebuild a hidden clone of the evidence pane so users can review
      // exactly which clues they found, with server-verified highlighting.
      const anchor = document.getElementById("evidence-review-anchor");
      if (anchor) {
        mission.evidence.forEach((ev) => {
          anchor.innerHTML += `<div class="mb-8" style="font-weight:600;">${ev.icon || ""} ${ev.label}</div>
            <div class="evidence-pane mb-16">${renderEvidenceFields(ev)}</div>`;
        });
        applyResultHighlighting(resultData);
      }
    }

    if (phase !== "submitting" && phase !== "result") {
      if (stopStopwatch) stopStopwatch();
      stopStopwatch = startStopwatch("mission-timer", elapsedSeconds);
    } else if (stopStopwatch) {
      stopStopwatch();
      stopStopwatch = null;
    }
  }

  return { init, retrySubmit };
})();
