# CyberShield — Architecture Notes

This replaces the heavier `docs/` deliverables in the original spec (SRS.pdf,
UseCase.png, ActivityDiagram.png, SequenceDiagram.png, ClassDiagram.png,
DFD diagrams, Presentation.pptx) with a single, accurate, version-controllable
markdown document. Those binary formats need manual diagram authorship and
go stale the moment the code changes; this file is kept in sync with the
actual implementation instead.

## 1. Stack

| Layer        | Technology |
|--------------|------------|
| Backend      | Flask 3 (Python) |
| Database     | SQLite via Python's built-in `sqlite3` (no ORM) |
| Frontend     | Server-rendered Jinja2 templates + vanilla JS (no build step, no framework) |
| PDF certs    | ReportLab |
| Auth         | Session-cookie based (no Flask-Login dependency) |

**Why no ORM / no Flask-SQLAlchemy / no Flask-Login?** To keep the project
installable with just `pip install -r requirements.txt` (3 packages) on any
machine, including offline classroom/lab PCs. `models/` is a thin
data-access layer over raw SQL instead of an ORM.

## 2. Request flow

```
Browser
  │  GET /investigation/3/play
  ▼
routes/investigation.py ──▶ services/mission_service.py ──▶ mission_data/*.json
  │                                  (renders [[clue::text]] markup to safe HTML spans)
  ▼
templates/missions/collect_evidence.html
  │  (embeds mission JSON, boots static/js/missions.js)
  ▼
Browser-side MissionEngine (missions.js)
  │  player clicks clue-spans, answers quiz
  │  POST /investigation/3/submit  { evidence_clicks, quiz_answers }
  ▼
routes/investigation.py ──▶ services/score_service.py
  │   re-grades using the RAW (unrendered) mission JSON as the answer key
  │   (never trusts a score from the client)
  ▼
models/mission.py, models/user.py, models/quiz.py, models/achievement.py
  ▼
services/certificate_service.py  (ReportLab → PDF on disk + certificates row)
  ▼
JSON result ──▶ MissionEngine renders the Results screen + confetti
```

## 3. Entity-Relationship Diagram

```mermaid
erDiagram
    USERS ||--o{ MISSION_PROGRESS : has
    USERS ||--o{ QUIZ_ATTEMPTS : has
    USERS ||--o{ USER_ACHIEVEMENTS : earns
    USERS ||--o{ CERTIFICATES : earns
    USERS ||--o{ CHAT_LOGS : sends
    ACHIEVEMENTS ||--o{ USER_ACHIEVEMENTS : unlocked_by

    USERS {
        int id PK
        string username
        string email
        string full_name
        string password_hash
        int xp
        bool is_admin
    }
    MISSION_PROGRESS {
        int id PK
        int user_id FK
        int mission_id
        string status
        int score
        float accuracy
        int stars
    }
    QUIZ_ATTEMPTS {
        int id PK
        int user_id FK
        int mission_id
        int question_index
        int selected_option
        bool is_correct
    }
    ACHIEVEMENTS {
        int id PK
        string code
        string name
        string condition_type
        int condition_value
    }
    USER_ACHIEVEMENTS {
        int id PK
        int user_id FK
        int achievement_id FK
    }
    CERTIFICATES {
        int id PK
        int user_id FK
        int mission_id
        string certificate_type
        string serial_number
        string file_path
    }
    CHAT_LOGS {
        int id PK
        int user_id FK
        string message
        string response
    }
```

Mission *content* (story, evidence, quiz, learning module) intentionally
lives outside the database, in `mission_data/*.json` — this means new
missions can be added or tuned by editing/adding a JSON file, with zero
schema migrations.

## 4. Anti-cheat / grading integrity

- The browser never sends a score — only *which clue-spans were clicked*
  and *which quiz options were selected*.
- `services/score_service.py` re-derives the score server-side from the
  raw (unrendered) mission JSON, which the browser never receives in full
  (the client only gets clue **labels**, not which ones are flagged
  `correct: true`).
- Elapsed time for the "fast investigation" bonus is tracked server-side
  in the session (`time.time()` at `/play`, compared at `/submit`), not
  trusted from the client payload.

## 5. Deliberate simplifications vs. the original folder spec

A few near-duplicate files from the original planning structure were
consolidated for a cleaner, more maintainable single source of truth:

- `models/role.py`, `evidence.py`, `evidence_category.py`, `answer.py`,
  `score.py`, `badge.py`, `leaderboard.py`, `report.py`, `notification.py`,
  `settings.py` → folded into `models/user.py`, `mission.py`, `quiz.py`,
  `achievement.py`, `certificate.py` (one file per *table*, not per *feature*).
- `templates/missions/complaint.html`, `evidence_analysis.html`,
  `suspect_analysis.html`, `report_submission.html`, `mission_result.html`,
  `mission_complete.html` → unified into one single-page app,
  `collect_evidence.html` + `static/js/missions.js`, so the whole
  investigation flow has no jarring full-page reloads between steps.
- `database/cybershield.sql`, `procedures.sql`, `triggers.sql` → not
  needed; all logic lives in Python (`services/score_service.py`) rather
  than stored procedures/triggers, for portability and testability.
- A full admin CRUD suite (`admin/users.html`, `roles.html`, etc.) was
  scoped down to a single read-only analytics dashboard
  (`templates/admin/dashboard.html`) — sufficient for an instructor
  overview without the surface area of a full back-office.
- `chatbot/*.json` per-topic files (`phishing.json`, `malware.json`, ...)
  were consolidated into one `chatbot/intents.json` knowledge base.

See the main `README.md` for the full setup/run instructions and a guide
to where everything lives.
