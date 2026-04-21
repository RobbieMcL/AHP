"""Dashboard / home route."""

from flask import Blueprint, render_template
from ..models import db, Meeting, Task, Theme

bp = Blueprint("main", __name__)


@bp.route("/")
def index():
    recent_meetings = (
        db.session.query(Meeting)
        .order_by(Meeting.meeting_date.desc())
        .limit(5)
        .all()
    )
    open_tasks = (
        db.session.query(Task)
        .filter(Task.status.in_(["new", "open", "in_progress", "blocked"]))
        .order_by(Task.priority.desc(), Task.due_date.asc())
        .limit(10)
        .all()
    )
    total_meetings = db.session.query(Meeting).count()
    total_tasks = db.session.query(Task).count()
    done_tasks = db.session.query(Task).filter(Task.status == "done").count()
    top_themes = (
        db.session.query(Theme)
        .order_by(Theme.occurrence_count.desc())
        .limit(8)
        .all()
    )

    return render_template(
        "index.html",
        recent_meetings=recent_meetings,
        open_tasks=open_tasks,
        total_meetings=total_meetings,
        total_tasks=total_tasks,
        done_tasks=done_tasks,
        top_themes=top_themes,
    )
