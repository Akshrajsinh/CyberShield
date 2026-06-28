# 🛡️ CyberShield — Interactive Cyber Crime Investigation Simulator

[![Tests](https://github.com/USERNAME/REPO/actions/workflows/tests.yml/badge.svg)](https://github.com/USERNAME/REPO/actions/workflows/tests.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

> "Learn Cyber Security by Solving Real Digital Crimes."

A fully working, playable web game where you act as a trainee investigator
at the **National Cyber Investigation Center**, solving 15 realistic cyber
crime cases — phishing, UPI/OTP/QR fraud, ransomware, crypto scams, deepfake
fraud, and more — by clicking through real evidence, identifying clues,
passing a knowledge-check quiz, and earning XP, badges, and downloadable PDF
certificates.

This is a complete Flask application, not a mockup — every button works.

---

## ✅ What's actually implemented

- **Full gameplay loop**: complaint → collect & analyze evidence (click
  suspicious text in emails/SMS/websites/QR codes/transactions/etc.) →
  suspect profile → 5-question quiz → server-graded results → learning
  summary → XP/stars/badges/certificate, exactly per the spec's Game Flow.
- **15 complete missions** (`mission_data/*.json`), each with real evidence,
  clickable clues (including intentional decoys), a 5-question quiz, and a
  "What happened / Why / How to prevent it / Best practices" learning module.
- **Fully responsive UI** — same single codebase adapts to phone, tablet,
  and desktop: an off-canvas sidebar drawer (with dimmed backdrop, tap-to-
  close) below 900px, 2-column KPI tiles instead of cramped 4-in-a-row on
  phones, horizontally-scrollable tables instead of crushed columns, and a
  topbar that progressively trims itself (full name → avatar-only, "New
  Complaint" label → icon-only, full rank pill → XP-only) down to 360px-wide
  devices.
- **Server-side anti-cheat grading** — the browser never sends a score, only
  raw clicks/answers; `services/score_service.py` grades against the
  unrendered answer key.
- **XP, ranks, 12 achievements/badges, leaderboard.**
- **Real downloadable PDF certificates** (ReportLab) — one per completed
  mission, plus a Master Certificate after all 15 are done.
- **Cyber Lab**: live Password Strength Checker, Hash Generator (SHA-256/MD5),
  and a simulated WHOIS lookup tool.
- **Cyber Buddy**: a rule-based chatbot (no external AI API/key needed)
  answering questions about every topic in the spec, with chat history.
- **Training Academy**: a knowledge hub covering every learning outcome
  from the spec, deep-linking into the relevant mission.
- **Admin dashboard** (read-only analytics: top trainees, per-mission
  difficulty/accuracy).
- **36 automated tests** (`tests/`, stdlib `unittest`) covering auth,
  full 15-mission playthroughs, grading edge cases, achievements,
  certificates, and the chatbot. All passing.

## 🧰 Tech stack

- **Backend:** Flask 3 (Python)
- **Database:** SQLite via Python's built-in `sqlite3` — **no ORM**, just
  plain SQL in `models/`. Easiest possible install footprint.
- **Frontend:** Server-rendered Jinja2 + vanilla JS (no npm/build step at all)
- **PDF certificates:** ReportLab
- **Auth:** simple session-cookie auth (no Flask-Login dependency)

Only **3** third-party packages are required (see `requirements.txt`):
`Flask`, `reportlab`, `python-dotenv`.

---

## 🚀 Quick start

```bash
# 1. (recommended) create a virtual environment
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 2. install dependencies
pip install -r requirements.txt

# 3. set up your local environment file (first time only)
cp .env.example .env            # Windows: copy .env.example .env

# 4. run it
python run.py
```

Then open **http://127.0.0.1:5000** in your browser.

The database (`instance/cybershield.db`) and all 12 achievement badges are
created automatically on first run — no manual migration step needed.

### Login

Two accounts are auto-created on first run:

| Username | Password   | Role   |
|----------|------------|--------|
| `demo`   | `demo1234` | Trainee (start playing immediately) |
| `admin`  | `admin1234`| Admin (can view `/admin/` analytics) |

...or just click **Create an account** on the login page.

### Running the test suite

```bash
python -m unittest discover -s tests -v
```

---

## 🗂️ Project structure

```
CyberShield/
├── app.py                 # Flask application factory (start here)
├── run.py                 # `python run.py` entry point
├── config.py               # Dev/prod/testing config + XP balance constants
├── requirements.txt
│
├── database/
│   ├── schema.sql          # All table definitions
│   └── seed_data.sql       # Achievement/badge catalogue seed
│
├── mission_data/           # ⭐ All 15 missions, as data, not code
│   └── mission01_phishing.json ... mission15_final_case.json
│
├── chatbot/
│   └── intents.json         # Cyber Buddy's knowledge base
│
├── models/                 # Thin data-access layer (raw SQL, no ORM)
├── services/                # Business logic: grading, certificates, chatbot, missions
├── routes/                  # Flask blueprints (one file per feature area)
├── utils/                   # Validators, password-strength checker, helpers
│
├── templates/                # Jinja2 templates (see below)
├── static/{css,js,images}/   # Styling + the interactive mission engine
│
├── certificates/generated/   # PDF certificates land here at runtime
├── tests/                     # unittest test suite (36 tests)
└── docs/ARCHITECTURE.md       # ER diagram + design notes
```

### The interactive mission engine

The actual "investigate evidence → quiz → results" experience is a single
page app per mission:

- `templates/missions/collect_evidence.html` boots it
- `static/js/missions.js` (`MissionEngine`) drives all four phases:
  **Evidence → Suspect → Quiz → Result**
- `services/mission_service.py` turns each mission's `[[clue_id::text]]`
  markup into safe, clickable `<span>` elements server-side
- `services/score_service.py` grades the submission against the *raw*
  mission JSON (the answer key never reaches the browser)

This was a deliberate design choice over the originally-sketched separate
`complaint.html` / `evidence_analysis.html` / `suspect_analysis.html` /
`report_submission.html` / `mission_result.html` page-per-step flow — a
single-page experience avoids jarring full-page reloads between every
click. See `docs/ARCHITECTURE.md` for the full list of intentional
consolidations vs. the original planning structure, and why.

### Adding a 16th mission

Drop a new `mission_data/mission16_whatever.json` following the same shape
as any existing mission file (id, title, briefing, evidence + clues, quiz,
learning module) — no code or database changes required. The engine,
grading, XP, and unlock-progression are all fully data-driven.

---

## 🎮 How scoring works (spec section 12)

| Action | XP |
|---|---|
| Evidence item correctly analyzed (≥1 real clue found) | +20 |
| Correct quiz answer | +10 |
| Fast investigation bonus | +15 |
| Perfect investigation (100% accuracy) | +50 |

Accuracy = 60% evidence-clue score + 40% quiz score. Stars: 90%+ → ★★★,
70%+ → ★★, 40%+ → ★, otherwise unrated. A mission certificate is awarded
at 50%+ accuracy; the Master Certificate unlocks after all 15 missions.

---

## 📦 Pushing this to GitHub

This folder is already a git repository with an initial commit, `.gitignore`,
`.gitattributes`, an MIT `LICENSE`, and a GitHub Actions workflow
(`.github/workflows/tests.yml`) that runs the test suite on every push/PR.
Secrets are kept out of version control — copy `.env.example` to `.env`
locally (the real `.env` is git-ignored).

```bash
cd CyberShield

# create an empty repo on GitHub first (no README/license -- you already have them), then:
git remote add origin https://github.com/<your-username>/<your-repo>.git
git branch -M main
git push -u origin main
```

After pushing, replace `USERNAME/REPO` in the badge URL near the top of
this README with your actual GitHub username/repo name so the Tests badge
renders correctly.

---

## ⚠️ Notes & honest limitations

- This is an **educational simulation**. The WHOIS tool is explicitly a
  simulated dataset (no real domain lookups), and the chatbot is a
  transparent rule-based keyword matcher — not a general-purpose AI.
- Password reset / email sending is stubbed (no SMTP configured) — see
  `templates/auth/forgot_password.html`.
- The admin dashboard is read-only analytics, not a full CRUD back-office.
- Heavy binary deliverables from the original plan (SRS.pdf, UML diagrams,
  a .pptx deck) were replaced with `docs/ARCHITECTURE.md`, which contains
  an equivalent ER diagram (Mermaid) and architecture notes that won't go
  stale the way a hand-drawn diagram would.

Have fun, Investigator. 🕵️‍♀️🛡️
