# Architecture — Meeting Intelligence PoC

## Overview

A local-first, single-user meeting intelligence application. Zero cloud dependencies in default mode. Built with Python + Flask + SQLite.

## Stack

| Layer | Technology | Reason |
|-------|-----------|--------|
| Language | Python 3.11 | Fast iteration, rich ecosystem, no build tooling needed |
| Web framework | Flask 3.x | Minimal footprint, server-rendered templates, no frontend build step |
| ORM | SQLAlchemy 2 via Flask-SQLAlchemy | Typed models, easy migrations, SQLite-native |
| Database | SQLite | Zero-config, file-based, local-first, sufficient for single user |
| Templates | Jinja2 (bundled with Flask) | Server-rendered HTML, no JS framework needed |
| Styling | Plain CSS (custom) | No build step, no npm, fast to modify |
| Analysis providers | Python classes (pluggable) | Clean abstraction; mock → manual → real API |

## Directory Layout

```
app/
├── __init__.py          Flask app factory
├── models.py            SQLAlchemy ORM models
├── routes/
│   ├── main.py          Dashboard
│   ├── meetings.py      Meeting CRUD + transcript import
│   ├── tasks.py         Task CRUD + status updates
│   ├── analysis.py      Run analysis, view results, compare
│   └── themes.py        Themes, stakeholders, coaching, insights
├── providers/
│   ├── base.py          Abstract provider + AnalysisResult dataclass
│   ├── mock.py          Canned mock analysis (no API)
│   ├── manual.py        Blank scaffold for manual entry
│   └── claude_provider.py  Anthropic Claude API (optional)
├── templates/           Jinja2 HTML templates
└── static/style.css     Single-file CSS

data/
└── sample_transcripts/  4 realistic sample transcripts

docs/                    This directory
instance/                SQLite database file (gitignored)
tests/                   pytest test suite
run.py                   Dev server entrypoint
init_db.py               Create tables
seed_data.py             Populate sample data + run mock analysis
requirements.txt         pip dependencies
.env.example             Environment variable template
```

## Data Model

### Core entities

```
Meeting
├── id, title, meeting_date, meeting_type, project
├── transcript (text), tags (comma string), notes
└── → MeetingPerson (many), Tasks (many), Analyses (many)

Person
├── id, name, role, organization, notes
└── → MeetingPerson (many)

Task
├── id, title, description, priority, owner, due_date
├── status: new | open | in_progress | blocked | done | cancelled
└── source_meeting_id → Meeting

MeetingAnalysis
├── id, meeting_id, profile_id, provider
├── executive_summary, detailed_summary
├── action_items (JSON), decisions (JSON)
├── unresolved_issues (JSON), coaching_notes (JSON)
├── recurring_themes (JSON), comparison_notes (JSON)
└── raw_output

CoachingNote
├── id, meeting_id, category, content, is_strength
└── (denormalized from MeetingAnalysis for fast queries)

Theme
├── id, name, occurrence_count, first_seen, last_seen
└── → MeetingTheme (many)

AnalysisProfile
├── id, name, display_name, description
├── focus_areas (JSON), system_prompt_hint
```

### Key relationships

- One Meeting → many Tasks (cascade delete)
- One Meeting → many MeetingAnalysis records (history preserved)
- One Meeting → many CoachingNote (extracted at analysis time)
- One Meeting → many MeetingTheme (themes upserted at analysis time)
- One MeetingAnalysis → one AnalysisProfile (nullable)

## Analysis Provider Abstraction

All providers implement `BaseProvider.analyze()` and return `AnalysisResult`:

```python
class BaseProvider(ABC):
    def analyze(transcript, profile_name, profile_description, prior_meetings) -> AnalysisResult
```

The factory function `get_provider(name)` selects the provider:

```
ANALYSIS_PROVIDER=mock    → MockProvider   (default, zero cost)
ANALYSIS_PROVIDER=manual  → ManualProvider (blank scaffold)
ANALYSIS_PROVIDER=claude  → ClaudeProvider (requires ANTHROPIC_API_KEY)
```

The Claude provider uses `claude-haiku-4-5-20251001` (cheapest capable model). The per-analysis cost is roughly $0.001–$0.005 for a typical transcript.

## Comparison Logic

`_find_prior_meetings()` in `analysis.py` scores candidate meetings by:
- Same `meeting_type` → +3
- Same `project` → +3
- Overlapping participants → +1 per person
- Overlapping tags → +1 per tag

Top 5 scoring candidates are passed to the provider as `prior_meetings`. The mock and Claude providers both use these to generate comparison insights.

## Adding a New Provider

1. Create `app/providers/my_provider.py` subclassing `BaseProvider`
2. Implement `name` property and `analyze()` method
3. Return an `AnalysisResult` dataclass
4. Register it in `app/providers/__init__.py`
5. Set `ANALYSIS_PROVIDER=my_provider` in `.env`

## Security Model

- Local-only by design in v0. No authentication, no HTTPS required.
- Never expose to the public internet without adding auth middleware.
- API key stored in environment variable, never in the database.

## Performance Characteristics

- SQLite is sufficient for hundreds of meetings and thousands of tasks.
- Analysis is synchronous (blocking). For large transcripts with a real API, consider moving to a background task queue (e.g. Celery + Redis) in v1.
- Template rendering is fast; no JS bundle to load.
