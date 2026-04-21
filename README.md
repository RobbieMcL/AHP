# Meeting Intelligence — Local PoC

A local-first meeting intelligence app for iPhone voice-note and meeting-reflection workflows. Stores transcripts, generates structured analysis, tracks action items, and surfaces coaching insights — all from a local SQLite database with no cloud dependencies required.

## What it does

- **Store meetings** with transcripts, participants, type, project, and tags
- **Generate structured analysis**: executive summary, decisions, action items, unresolved issues, coaching notes, recurring themes
- **Compare meetings** against prior related meetings to surface patterns, recurring blockers, and stakeholder changes
- **Track tasks** extracted from analysis, with priority, status, owner, and due date
- **Mark tasks complete** with one click
- **Coaching overview** across all meetings — strengths and growth areas
- **Recurring themes** dashboard across your meeting history
- **Works without any API key** — mock analysis mode runs fully offline

---

## Quick Start (5 minutes)

### 1. Clone and install

```bash
cd /path/to/AHP
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Initialize the database

```bash
python init_db.py
```

### 3. Seed with sample data (optional but recommended)

```bash
python seed_data.py
```

This loads 4 realistic sample meetings with transcripts, 8 tasks, stakeholders, themes, and pre-run mock analysis.

### 4. Run

```bash
python run.py
```

Open `http://127.0.0.1:5000` in your browser.

---

## Using Claude API for real analysis (optional)

Copy `.env.example` to `.env` and fill in your key:

```bash
cp .env.example .env
# edit .env:
ANTHROPIC_API_KEY=sk-ant-...
ANALYSIS_PROVIDER=claude
```

The app uses `claude-haiku-4-5-20251001` (the cheapest capable model). A typical meeting analysis costs ~$0.001–$0.005.

If no key is set, the app defaults to `mock` mode automatically.

---

## Core Workflows

### Import a transcript

1. Go to **Import Transcript** in the left nav
2. Paste your transcript text (from Otter.ai, dictation, manual notes)
3. Set meeting type, date, and project
4. Click **Import & Create Meeting**
5. From the meeting detail page, click **Run Analysis**
6. Choose an analysis profile and click **Run Analysis →**

### Run analysis on a meeting

1. Open any meeting
2. Click **Run Analysis**
3. Choose a profile:
   - **Executive Meeting** — decisions, budget, headcount, executive presence
   - **Stakeholder Alignment** — scope, blockers, cross-functional dynamics
   - **Personal Debrief** — self-reflection, habits, communication patterns
4. Provider options:
   - **Mock** — instant, no API, realistic canned output
   - **Manual** — blank scaffold to fill in yourself
   - **Claude API** — real AI analysis (requires `ANTHROPIC_API_KEY`)

### Track tasks

- Tasks are auto-created from action items when analysis runs
- Go to **Tasks** to see all tasks, filter by status or priority
- Click **✓** to mark done, or use the status dropdown for other transitions
- Create manual tasks from **+ New Task**

### View insights

- **Insights Overview** — completion rate, top themes, coaching snapshot
- **Themes** — all recurring themes with frequency counts
- **Stakeholders** — everyone who appears in your meetings
- **Coaching** — all coaching notes grouped by category

---

## Analysis Profiles

| Profile | Best for | Focus |
|---------|---------|-------|
| Executive Meeting | Board prep, leadership syncs, resource decisions | Decisions, risk, executive presence, budget |
| Stakeholder Alignment | Cross-team alignment, external partner meetings | Scope, blockers, commitments, relationship dynamics |
| Personal Debrief | Weekly reviews, post-mortems, voice notes | Communication patterns, habits, growth areas |

---

## Sample Transcripts

Four sample transcripts are included in `data/sample_transcripts/`:

| File | Meeting |
|------|---------|
| `exec_q3_planning.txt` | Q3 budget/headcount/roadmap executive session |
| `stakeholder_alignment.txt` | Product-engineering mobile redesign scope alignment |
| `personal_debrief.txt` | Personal voice note debrief on the week |
| `prior_exec_q2_review.txt` | Q2 retrospective (used for comparison) |

---

## Running Tests

```bash
pip install pytest
pytest tests/ -v
```

---

## Environment Variables

See `.env.example` for full list. Key variables:

| Variable | Default | Description |
|----------|---------|-------------|
| `ANALYSIS_PROVIDER` | `mock` | `mock`, `manual`, or `claude` |
| `ANTHROPIC_API_KEY` | (empty) | Required only for `claude` provider |
| `FLASK_SECRET_KEY` | `dev-secret-change-me` | Change for any persistent deployment |
| `DATABASE_URL` | `sqlite:///instance/meeting_intelligence.db` | SQLite path or other SQLAlchemy URL |

---

## Architecture Summary

```
Flask (Python) → Jinja2 templates → plain CSS
     ↓
SQLAlchemy ORM → SQLite (local file)
     ↓
Analysis Providers:
  MockProvider     — zero deps, instant
  ManualProvider   — blank scaffold
  ClaudeProvider   — Anthropic API (optional)
```

See `docs/architecture.md` for full design details.

See `docs/future_shortcuts_integration.md` for how to wire up iPhone Shortcuts for one-tap voice capture.

---

## What Remains Manual (v0 limitations)

| Capability | Status |
|-----------|--------|
| Transcript capture from iPhone | Manual paste/import. See `docs/future_shortcuts_integration.md` for automation path. |
| Real AI analysis | Requires `ANTHROPIC_API_KEY`. Mock mode is always available. |
| Comparison insights with real AI | Same — mock comparison is canned; Claude provider generates real comparison. |
| Background analysis jobs | Analysis is synchronous. Long transcripts may pause the UI briefly. |
| Authentication / multi-user | Not implemented. Local single-user only. |
| File upload (audio → transcription) | Not implemented. Whisper integration path described in shortcuts doc. |

---

## Next Upgrade Steps

1. **Add the iPhone Shortcuts API endpoint** (`/api/import` with JSON POST) — ~30 min
2. **Add Tailscale** for secure remote access from iPhone
3. **Upgrade to Claude provider** for real coaching and comparison insights
4. **Add Whisper audio transcription** for direct `.m4a` voice note import
5. **Add background task queue** (Celery) for async analysis on long transcripts
6. **Add auth middleware** (e.g. HTTP basic auth) before any network exposure
