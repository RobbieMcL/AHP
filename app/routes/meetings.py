"""Meeting CRUD routes."""

import json
from datetime import date, datetime

from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app

from ..models import db, Meeting, Person, MeetingPerson, AnalysisProfile, MeetingAnalysis, Theme, MeetingTheme

bp = Blueprint("meetings", __name__)

MEETING_TYPES = [
    ("general", "General"),
    ("executive_meeting", "Executive Meeting"),
    ("stakeholder_alignment", "Stakeholder Alignment"),
    ("personal_debrief", "Personal Debrief"),
    ("one_on_one", "1:1"),
    ("team_sync", "Team Sync"),
    ("client_meeting", "Client Meeting"),
    ("interview", "Interview"),
    ("retrospective", "Retrospective"),
]


@bp.route("/")
def list_meetings():
    meetings = (
        db.session.query(Meeting)
        .order_by(Meeting.meeting_date.desc())
        .all()
    )
    return render_template("meetings/list.html", meetings=meetings)


@bp.route("/new", methods=["GET", "POST"])
def new_meeting():
    profiles = db.session.query(AnalysisProfile).all()

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        if not title:
            flash("Title is required.", "error")
            return render_template("meetings/form.html", meeting=None, profiles=profiles, meeting_types=MEETING_TYPES)

        meeting_date_str = request.form.get("meeting_date", "")
        try:
            meeting_date = datetime.strptime(meeting_date_str, "%Y-%m-%d").date() if meeting_date_str else date.today()
        except ValueError:
            meeting_date = date.today()

        meeting = Meeting(
            title=title,
            meeting_date=meeting_date,
            meeting_type=request.form.get("meeting_type", "general"),
            project=request.form.get("project", "").strip(),
            transcript=request.form.get("transcript", "").strip(),
            tags=request.form.get("tags", "").strip(),
            notes=request.form.get("notes", "").strip(),
        )
        db.session.add(meeting)
        db.session.flush()

        # Handle participants
        participants_raw = request.form.get("participants", "")
        for name in participants_raw.split(","):
            name = name.strip()
            if not name:
                continue
            person = db.session.query(Person).filter_by(name=name).first()
            if not person:
                person = Person(name=name)
                db.session.add(person)
                db.session.flush()
            mp = MeetingPerson(meeting_id=meeting.id, person_id=person.id)
            db.session.add(mp)

        db.session.commit()
        flash(f'Meeting "{meeting.title}" created.', "success")
        return redirect(url_for("meetings.detail", meeting_id=meeting.id))

    return render_template("meetings/form.html", meeting=None, profiles=profiles, meeting_types=MEETING_TYPES)


@bp.route("/<int:meeting_id>")
def detail(meeting_id: int):
    meeting = db.session.get(Meeting, meeting_id)
    if not meeting:
        flash("Meeting not found.", "error")
        return redirect(url_for("meetings.list_meetings"))

    profiles = db.session.query(AnalysisProfile).all()
    analyses = (
        db.session.query(MeetingAnalysis)
        .filter_by(meeting_id=meeting_id)
        .order_by(MeetingAnalysis.created_at.desc())
        .all()
    )
    return render_template("meetings/detail.html", meeting=meeting, analyses=analyses, profiles=profiles)


@bp.route("/<int:meeting_id>/edit", methods=["GET", "POST"])
def edit_meeting(meeting_id: int):
    meeting = db.session.get(Meeting, meeting_id)
    if not meeting:
        flash("Meeting not found.", "error")
        return redirect(url_for("meetings.list_meetings"))

    profiles = db.session.query(AnalysisProfile).all()

    if request.method == "POST":
        meeting.title = request.form.get("title", meeting.title).strip()
        meeting_date_str = request.form.get("meeting_date", "")
        if meeting_date_str:
            try:
                meeting.meeting_date = datetime.strptime(meeting_date_str, "%Y-%m-%d").date()
            except ValueError:
                pass
        meeting.meeting_type = request.form.get("meeting_type", meeting.meeting_type)
        meeting.project = request.form.get("project", "").strip()
        meeting.transcript = request.form.get("transcript", "").strip()
        meeting.tags = request.form.get("tags", "").strip()
        meeting.notes = request.form.get("notes", "").strip()

        # Re-sync participants
        for mp in list(meeting.meeting_people):
            db.session.delete(mp)
        db.session.flush()

        participants_raw = request.form.get("participants", "")
        for name in participants_raw.split(","):
            name = name.strip()
            if not name:
                continue
            person = db.session.query(Person).filter_by(name=name).first()
            if not person:
                person = Person(name=name)
                db.session.add(person)
                db.session.flush()
            mp = MeetingPerson(meeting_id=meeting.id, person_id=person.id)
            db.session.add(mp)

        db.session.commit()
        flash("Meeting updated.", "success")
        return redirect(url_for("meetings.detail", meeting_id=meeting.id))

    return render_template("meetings/form.html", meeting=meeting, profiles=profiles, meeting_types=MEETING_TYPES)


@bp.route("/<int:meeting_id>/delete", methods=["POST"])
def delete_meeting(meeting_id: int):
    meeting = db.session.get(Meeting, meeting_id)
    if meeting:
        db.session.delete(meeting)
        db.session.commit()
        flash("Meeting deleted.", "info")
    return redirect(url_for("meetings.list_meetings"))


@bp.route("/import", methods=["GET", "POST"])
def import_transcript():
    """Quick import: paste a transcript and create a meeting from it."""
    profiles = db.session.query(AnalysisProfile).all()
    if request.method == "POST":
        title = request.form.get("title", "").strip() or f"Imported Meeting {date.today()}"
        transcript = request.form.get("transcript", "").strip()
        meeting_type = request.form.get("meeting_type", "general")

        meeting_date_str = request.form.get("meeting_date", "")
        try:
            meeting_date = datetime.strptime(meeting_date_str, "%Y-%m-%d").date() if meeting_date_str else date.today()
        except ValueError:
            meeting_date = date.today()

        meeting = Meeting(
            title=title,
            meeting_date=meeting_date,
            meeting_type=meeting_type,
            project=request.form.get("project", "").strip(),
            transcript=transcript,
            tags=request.form.get("tags", "").strip(),
        )
        db.session.add(meeting)
        db.session.commit()
        flash(f'Transcript imported as "{meeting.title}".', "success")
        return redirect(url_for("meetings.detail", meeting_id=meeting.id))

    return render_template("meetings/import.html", profiles=profiles, meeting_types=MEETING_TYPES)
