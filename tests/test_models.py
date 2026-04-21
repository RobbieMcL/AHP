"""Tests for core models."""

import json
import pytest
from datetime import date

from app import create_app
from app.models import db, Meeting, Task, Person, MeetingPerson, AnalysisProfile, MeetingAnalysis, Theme


@pytest.fixture
def app():
    application = create_app({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
        "WTF_CSRF_ENABLED": False,
    })
    with application.app_context():
        db.create_all()
        yield application
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def ctx(app):
    with app.app_context():
        yield


class TestMeetingModel:
    def test_create_meeting(self, ctx):
        m = Meeting(title="Test Meeting", meeting_date=date(2026, 4, 1))
        db.session.add(m)
        db.session.commit()
        assert m.id is not None
        assert m.title == "Test Meeting"

    def test_tags_list(self, ctx):
        m = Meeting(title="T", meeting_date=date.today(), tags="alpha, beta, gamma")
        db.session.add(m)
        db.session.commit()
        assert m.tags_list == ["alpha", "beta", "gamma"]

    def test_empty_tags_list(self, ctx):
        m = Meeting(title="T", meeting_date=date.today())
        db.session.add(m)
        db.session.commit()
        assert m.tags_list == []

    def test_participants_via_meeting_people(self, ctx):
        m = Meeting(title="T", meeting_date=date.today())
        p = Person(name="Alice")
        db.session.add_all([m, p])
        db.session.flush()
        mp = MeetingPerson(meeting_id=m.id, person_id=p.id)
        db.session.add(mp)
        db.session.commit()
        assert len(m.participants) == 1
        assert m.participants[0].name == "Alice"

    def test_latest_analysis_returns_most_recent(self, ctx):
        m = Meeting(title="T", meeting_date=date.today())
        db.session.add(m)
        db.session.flush()
        a1 = MeetingAnalysis(meeting_id=m.id, executive_summary="old")
        db.session.add(a1)
        db.session.flush()
        from datetime import datetime, timedelta
        a2 = MeetingAnalysis(
            meeting_id=m.id,
            executive_summary="new",
            created_at=datetime.utcnow() + timedelta(seconds=1),
        )
        db.session.add(a2)
        db.session.commit()
        assert m.latest_analysis.executive_summary == "new"


class TestTaskModel:
    def test_create_task(self, ctx):
        t = Task(title="Do something", priority="high", status="new")
        db.session.add(t)
        db.session.commit()
        assert t.id is not None
        assert t.status == "new"

    def test_task_statuses(self, ctx):
        assert "done" in Task.STATUSES
        assert "blocked" in Task.STATUSES
        assert "cancelled" in Task.STATUSES

    def test_task_priorities(self, ctx):
        assert "critical" in Task.PRIORITIES
        assert "high" in Task.PRIORITIES


class TestMeetingAnalysis:
    def test_json_list_properties(self, ctx):
        m = Meeting(title="T", meeting_date=date.today())
        db.session.add(m)
        db.session.flush()
        a = MeetingAnalysis(
            meeting_id=m.id,
            action_items=json.dumps([{"title": "Do it", "priority": "high"}]),
            decisions=json.dumps(["Decision A"]),
            recurring_themes=json.dumps(["theme1", "theme2"]),
        )
        db.session.add(a)
        db.session.commit()
        assert a.action_items_list == [{"title": "Do it", "priority": "high"}]
        assert a.decisions_list == ["Decision A"]
        assert a.recurring_themes_list == ["theme1", "theme2"]

    def test_empty_json_returns_empty_list(self, ctx):
        m = Meeting(title="T", meeting_date=date.today())
        db.session.add(m)
        db.session.flush()
        a = MeetingAnalysis(meeting_id=m.id)
        db.session.add(a)
        db.session.commit()
        assert a.action_items_list == []
        assert a.decisions_list == []


class TestThemeModel:
    def test_theme_upsert_pattern(self, ctx):
        t = Theme(name="budget", occurrence_count=1)
        db.session.add(t)
        db.session.commit()
        t.occurrence_count += 1
        db.session.commit()
        refreshed = db.session.get(Theme, t.id)
        assert refreshed.occurrence_count == 2
