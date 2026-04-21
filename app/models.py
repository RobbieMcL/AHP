"""SQLAlchemy models for Meeting Intelligence."""

import json
from datetime import datetime, date

from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class Person(db.Model):
    __tablename__ = "people"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(200))
    organization = db.Column(db.String(200))
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    meeting_people = db.relationship("MeetingPerson", back_populates="person", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Person {self.name}>"


class MeetingPerson(db.Model):
    __tablename__ = "meeting_people"

    id = db.Column(db.Integer, primary_key=True)
    meeting_id = db.Column(db.Integer, db.ForeignKey("meetings.id", ondelete="CASCADE"), nullable=False)
    person_id = db.Column(db.Integer, db.ForeignKey("people.id", ondelete="CASCADE"), nullable=False)
    role_in_meeting = db.Column(db.String(100))

    meeting = db.relationship("Meeting", back_populates="meeting_people")
    person = db.relationship("Person", back_populates="meeting_people")


class Theme(db.Model):
    __tablename__ = "themes"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False, unique=True)
    description = db.Column(db.Text)
    first_seen = db.Column(db.DateTime, default=datetime.utcnow)
    last_seen = db.Column(db.DateTime, default=datetime.utcnow)
    occurrence_count = db.Column(db.Integer, default=1)

    meeting_themes = db.relationship("MeetingTheme", back_populates="theme", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Theme {self.name}>"


class MeetingTheme(db.Model):
    __tablename__ = "meeting_themes"

    id = db.Column(db.Integer, primary_key=True)
    meeting_id = db.Column(db.Integer, db.ForeignKey("meetings.id", ondelete="CASCADE"), nullable=False)
    theme_id = db.Column(db.Integer, db.ForeignKey("themes.id", ondelete="CASCADE"), nullable=False)

    meeting = db.relationship("Meeting", back_populates="meeting_themes")
    theme = db.relationship("Theme", back_populates="meeting_themes")


class AnalysisProfile(db.Model):
    __tablename__ = "analysis_profiles"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)
    display_name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    focus_areas = db.Column(db.Text)   # JSON list of strings
    system_prompt_hint = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    analyses = db.relationship("MeetingAnalysis", back_populates="profile")

    @property
    def focus_areas_list(self):
        if self.focus_areas:
            return json.loads(self.focus_areas)
        return []

    def __repr__(self):
        return f"<AnalysisProfile {self.name}>"


class Meeting(db.Model):
    __tablename__ = "meetings"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(300), nullable=False)
    meeting_date = db.Column(db.Date, nullable=False, default=date.today)
    meeting_type = db.Column(db.String(100), nullable=False, default="general")
    project = db.Column(db.String(200))
    transcript = db.Column(db.Text)
    tags = db.Column(db.String(500))   # comma-separated
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    meeting_people = db.relationship("MeetingPerson", back_populates="meeting", cascade="all, delete-orphan")
    meeting_themes = db.relationship("MeetingTheme", back_populates="meeting", cascade="all, delete-orphan")
    tasks = db.relationship("Task", back_populates="source_meeting", cascade="all, delete-orphan")
    analyses = db.relationship("MeetingAnalysis", back_populates="meeting", cascade="all, delete-orphan")
    coaching_notes = db.relationship("CoachingNote", back_populates="meeting", cascade="all, delete-orphan")

    @property
    def tags_list(self):
        if self.tags:
            return [t.strip() for t in self.tags.split(",") if t.strip()]
        return []

    @property
    def participants(self):
        return [mp.person for mp in self.meeting_people]

    @property
    def latest_analysis(self):
        if self.analyses:
            return sorted(self.analyses, key=lambda a: a.created_at, reverse=True)[0]
        return None

    def __repr__(self):
        return f"<Meeting {self.title}>"


class Task(db.Model):
    __tablename__ = "tasks"

    STATUSES = ["new", "open", "in_progress", "blocked", "done", "cancelled"]
    PRIORITIES = ["low", "medium", "high", "critical"]

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(300), nullable=False)
    description = db.Column(db.Text)
    priority = db.Column(db.String(20), nullable=False, default="medium")
    owner = db.Column(db.String(200))
    due_date = db.Column(db.Date)
    status = db.Column(db.String(20), nullable=False, default="new")
    source_meeting_id = db.Column(db.Integer, db.ForeignKey("meetings.id", ondelete="SET NULL"))
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    source_meeting = db.relationship("Meeting", back_populates="tasks")

    def __repr__(self):
        return f"<Task {self.title}>"


class MeetingAnalysis(db.Model):
    __tablename__ = "meeting_analyses"

    id = db.Column(db.Integer, primary_key=True)
    meeting_id = db.Column(db.Integer, db.ForeignKey("meetings.id", ondelete="CASCADE"), nullable=False)
    profile_id = db.Column(db.Integer, db.ForeignKey("analysis_profiles.id", ondelete="SET NULL"))
    provider = db.Column(db.String(50), default="mock")

    # Structured analysis fields (stored as JSON text)
    executive_summary = db.Column(db.Text)
    detailed_summary = db.Column(db.Text)
    action_items = db.Column(db.Text)      # JSON list of dicts
    decisions = db.Column(db.Text)         # JSON list of strings
    unresolved_issues = db.Column(db.Text) # JSON list of strings
    coaching_notes = db.Column(db.Text)    # JSON list of dicts
    recurring_themes = db.Column(db.Text)  # JSON list of strings
    comparison_notes = db.Column(db.Text)  # JSON dict
    raw_output = db.Column(db.Text)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    meeting = db.relationship("Meeting", back_populates="analyses")
    profile = db.relationship("AnalysisProfile", back_populates="analyses")

    def _load(self, field):
        val = getattr(self, field)
        if val:
            try:
                return json.loads(val)
            except (json.JSONDecodeError, TypeError):
                return []
        return []

    @property
    def action_items_list(self):
        return self._load("action_items")

    @property
    def decisions_list(self):
        return self._load("decisions")

    @property
    def unresolved_issues_list(self):
        return self._load("unresolved_issues")

    @property
    def coaching_notes_list(self):
        return self._load("coaching_notes")

    @property
    def recurring_themes_list(self):
        return self._load("recurring_themes")

    @property
    def comparison_notes_dict(self):
        val = self.comparison_notes
        if val:
            try:
                return json.loads(val)
            except (json.JSONDecodeError, TypeError):
                return {}
        return {}

    def __repr__(self):
        return f"<MeetingAnalysis meeting={self.meeting_id} profile={self.profile_id}>"


class CoachingNote(db.Model):
    __tablename__ = "coaching_notes"

    CATEGORIES = ["communication", "leadership", "preparation", "follow_through", "relationships", "general"]

    id = db.Column(db.Integer, primary_key=True)
    meeting_id = db.Column(db.Integer, db.ForeignKey("meetings.id", ondelete="CASCADE"), nullable=False)
    category = db.Column(db.String(50), nullable=False, default="general")
    content = db.Column(db.Text, nullable=False)
    is_strength = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    meeting = db.relationship("Meeting", back_populates="coaching_notes")

    def __repr__(self):
        return f"<CoachingNote {self.category}>"


class MeetingComparison(db.Model):
    __tablename__ = "meeting_comparisons"

    id = db.Column(db.Integer, primary_key=True)
    meeting_id = db.Column(db.Integer, db.ForeignKey("meetings.id", ondelete="CASCADE"), nullable=False)
    compared_to_id = db.Column(db.Integer, db.ForeignKey("meetings.id", ondelete="CASCADE"), nullable=False)
    recurring_themes = db.Column(db.Text)          # JSON
    unresolved_issues = db.Column(db.Text)         # JSON
    stakeholder_changes = db.Column(db.Text)       # JSON
    communication_weaknesses = db.Column(db.Text)  # JSON
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    meeting = db.relationship("Meeting", foreign_keys=[meeting_id])
    compared_to = db.relationship("Meeting", foreign_keys=[compared_to_id])

    def __repr__(self):
        return f"<MeetingComparison {self.meeting_id} vs {self.compared_to_id}>"
