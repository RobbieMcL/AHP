"""Themes and stakeholders overview routes."""

from flask import Blueprint, render_template, request
from ..models import db, Theme, Person, CoachingNote, Meeting, Task

bp = Blueprint("themes", __name__)


@bp.route("/")
def list_themes():
    themes = (
        db.session.query(Theme)
        .order_by(Theme.occurrence_count.desc())
        .all()
    )
    return render_template("themes/list.html", themes=themes)


@bp.route("/stakeholders")
def stakeholders():
    people = (
        db.session.query(Person)
        .order_by(Person.name)
        .all()
    )
    return render_template("themes/stakeholders.html", people=people)


@bp.route("/coaching")
def coaching_overview():
    notes = (
        db.session.query(CoachingNote)
        .order_by(CoachingNote.created_at.desc())
        .all()
    )
    # Group by category
    by_category: dict[str, list] = {}
    for note in notes:
        by_category.setdefault(note.category, []).append(note)
    return render_template("themes/coaching.html", by_category=by_category)


@bp.route("/insights")
def insights():
    total_meetings = db.session.query(Meeting).count()
    total_tasks = db.session.query(Task).count()
    open_tasks = db.session.query(Task).filter(Task.status.in_(["new", "open", "in_progress", "blocked"])).count()
    done_tasks = db.session.query(Task).filter(Task.status == "done").count()
    top_themes = db.session.query(Theme).order_by(Theme.occurrence_count.desc()).limit(10).all()
    strengths = db.session.query(CoachingNote).filter_by(is_strength=True).order_by(CoachingNote.created_at.desc()).limit(5).all()
    weaknesses = db.session.query(CoachingNote).filter_by(is_strength=False).order_by(CoachingNote.created_at.desc()).limit(5).all()

    return render_template(
        "themes/insights.html",
        total_meetings=total_meetings,
        total_tasks=total_tasks,
        open_tasks=open_tasks,
        done_tasks=done_tasks,
        top_themes=top_themes,
        strengths=strengths,
        weaknesses=weaknesses,
    )
