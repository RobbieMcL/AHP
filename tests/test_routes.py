"""Smoke tests for Flask routes."""

import json
import pytest
from datetime import date

from app import create_app
from app.models import db, Meeting, Task, AnalysisProfile, Person


@pytest.fixture
def app():
    application = create_app({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
        "ANALYSIS_PROVIDER": "mock",
    })
    with application.app_context():
        db.create_all()
        # Seed a profile
        db.session.add(AnalysisProfile(
            name="executive_meeting",
            display_name="Executive Meeting",
            description="Test profile",
        ))
        db.session.commit()
        yield application
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


class TestMainRoutes:
    def test_index(self, client):
        r = client.get("/")
        assert r.status_code == 200
        assert b"Dashboard" in r.data or b"Meeting Intelligence" in r.data


class TestMeetingRoutes:
    def test_list_meetings_empty(self, client):
        r = client.get("/meetings/")
        assert r.status_code == 200

    def test_new_meeting_get(self, client):
        r = client.get("/meetings/new")
        assert r.status_code == 200

    def test_create_meeting(self, client):
        r = client.post("/meetings/new", data={
            "title": "Test Meeting",
            "meeting_date": "2026-04-01",
            "meeting_type": "general",
            "transcript": "Hello world transcript",
            "tags": "test",
            "participants": "Alice, Bob",
        }, follow_redirects=True)
        assert r.status_code == 200

    def test_meeting_detail(self, client, app):
        with app.app_context():
            m = Meeting(title="Detail Test", meeting_date=date.today())
            db.session.add(m)
            db.session.commit()
            mid = m.id
        r = client.get(f"/meetings/{mid}")
        assert r.status_code == 200

    def test_import_transcript_get(self, client):
        r = client.get("/meetings/import")
        assert r.status_code == 200

    def test_import_transcript_post(self, client):
        r = client.post("/meetings/import", data={
            "title": "Imported",
            "meeting_date": "2026-04-01",
            "meeting_type": "general",
            "transcript": "Some transcript text",
        }, follow_redirects=True)
        assert r.status_code == 200


class TestTaskRoutes:
    def test_list_tasks_empty(self, client):
        r = client.get("/tasks/")
        assert r.status_code == 200

    def test_create_task(self, client):
        r = client.post("/tasks/new", data={
            "title": "Test Task",
            "priority": "high",
            "status": "new",
            "owner": "Alice",
        }, follow_redirects=True)
        assert r.status_code == 200

    def test_complete_task(self, client, app):
        with app.app_context():
            t = Task(title="Complete me", priority="medium", status="open")
            db.session.add(t)
            db.session.commit()
            tid = t.id
        r = client.post(f"/tasks/{tid}/complete", follow_redirects=True)
        assert r.status_code == 200
        with app.app_context():
            refreshed = db.session.get(Task, tid)
            assert refreshed.status == "done"

    def test_status_update(self, client, app):
        with app.app_context():
            t = Task(title="Status test", priority="low", status="new")
            db.session.add(t)
            db.session.commit()
            tid = t.id
        r = client.post(f"/tasks/{tid}/status", data={"status": "in_progress"}, follow_redirects=True)
        assert r.status_code == 200
        with app.app_context():
            refreshed = db.session.get(Task, tid)
            assert refreshed.status == "in_progress"


class TestAnalysisRoutes:
    def _make_meeting(self, app):
        with app.app_context():
            m = Meeting(
                title="Analysis Test Meeting",
                meeting_date=date.today(),
                meeting_type="executive_meeting",
                transcript="We discussed budget and decided to cut costs.",
            )
            db.session.add(m)
            db.session.commit()
            return m.id

    def test_run_analysis_get(self, client, app):
        mid = self._make_meeting(app)
        r = client.get(f"/analysis/run/{mid}")
        assert r.status_code == 200

    def test_run_analysis_post_mock(self, client, app):
        mid = self._make_meeting(app)
        r = client.post(f"/analysis/run/{mid}", data={
            "provider_override": "mock",
        }, follow_redirects=True)
        assert r.status_code == 200

    def test_view_analysis(self, client, app):
        mid = self._make_meeting(app)
        r = client.post(f"/analysis/run/{mid}", data={"provider_override": "mock"}, follow_redirects=False)
        # Follow the redirect to get the analysis ID from the URL
        assert r.status_code in (200, 302)


class TestThemeRoutes:
    def test_themes_list(self, client):
        r = client.get("/themes/")
        assert r.status_code == 200

    def test_stakeholders(self, client):
        r = client.get("/themes/stakeholders")
        assert r.status_code == 200

    def test_coaching_overview(self, client):
        r = client.get("/themes/coaching")
        assert r.status_code == 200

    def test_insights(self, client):
        r = client.get("/themes/insights")
        assert r.status_code == 200
