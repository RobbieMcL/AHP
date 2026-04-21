"""Analysis routes — trigger analysis, view results, compare meetings."""

import json
from datetime import timedelta

from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app

from ..models import db, Meeting, MeetingAnalysis, AnalysisProfile, Task, Theme, MeetingTheme, CoachingNote
from ..providers import get_provider

bp = Blueprint("analysis", __name__)


def _find_prior_meetings(meeting: Meeting, limit: int = 5) -> list[Meeting]:
    """Find meetings related by type, project, participants, or tags."""
    query = db.session.query(Meeting).filter(
        Meeting.id != meeting.id,
        Meeting.meeting_date < meeting.meeting_date,
    )
    candidates = query.order_by(Meeting.meeting_date.desc()).all()

    scored = []
    participant_ids = {mp.person_id for mp in meeting.meeting_people}
    tags = set(meeting.tags_list)

    for candidate in candidates:
        score = 0
        if candidate.meeting_type == meeting.meeting_type:
            score += 3
        if candidate.project and candidate.project == meeting.project:
            score += 3
        candidate_participant_ids = {mp.person_id for mp in candidate.meeting_people}
        overlap = participant_ids & candidate_participant_ids
        score += len(overlap)
        candidate_tags = set(candidate.tags_list)
        tag_overlap = tags & candidate_tags
        score += len(tag_overlap)
        if score > 0:
            scored.append((score, candidate))

    scored.sort(key=lambda x: (-x[0], -x[1].id))
    return [c for _, c in scored[:limit]]


def _prior_meetings_to_dicts(meetings: list[Meeting]) -> list[dict]:
    result = []
    for m in meetings:
        analysis = m.latest_analysis
        summary = ""
        if analysis:
            summary = analysis.executive_summary or ""
        result.append({
            "id": m.id,
            "title": m.title,
            "date": m.meeting_date.isoformat(),
            "meeting_type": m.meeting_type,
            "project": m.project or "",
            "summary": summary,
        })
    return result


def _persist_analysis(meeting: Meeting, result, profile: AnalysisProfile | None):
    """Store an AnalysisResult into the database."""
    analysis = MeetingAnalysis(
        meeting_id=meeting.id,
        profile_id=profile.id if profile else None,
        provider=result.provider,
        executive_summary=result.executive_summary,
        detailed_summary=result.detailed_summary,
        action_items=json.dumps(result.action_items),
        decisions=json.dumps(result.decisions),
        unresolved_issues=json.dumps(result.unresolved_issues),
        coaching_notes=json.dumps(result.coaching_notes),
        recurring_themes=json.dumps(result.recurring_themes),
        comparison_notes=json.dumps(result.comparison_notes),
        raw_output=result.raw_output,
    )
    db.session.add(analysis)
    db.session.flush()

    # Persist coaching notes as first-class objects
    for cn_dict in result.coaching_notes:
        cn = CoachingNote(
            meeting_id=meeting.id,
            category=cn_dict.get("category", "general"),
            content=cn_dict.get("note", ""),
            is_strength=cn_dict.get("is_strength", False),
        )
        db.session.add(cn)

    # Upsert themes
    for theme_name in result.recurring_themes:
        theme_name = theme_name.strip()
        if not theme_name:
            continue
        theme = db.session.query(Theme).filter_by(name=theme_name).first()
        if not theme:
            theme = Theme(name=theme_name)
            db.session.add(theme)
            db.session.flush()
        else:
            theme.occurrence_count += 1
            from datetime import datetime
            theme.last_seen = datetime.utcnow()
        # Avoid duplicate meeting-theme links
        existing = db.session.query(MeetingTheme).filter_by(
            meeting_id=meeting.id, theme_id=theme.id
        ).first()
        if not existing:
            db.session.add(MeetingTheme(meeting_id=meeting.id, theme_id=theme.id))

    # Auto-create tasks from action items
    for item in result.action_items:
        due_date = None
        due_days = item.get("due_days")
        if due_days:
            from datetime import date
            due_date = date.today() + timedelta(days=int(due_days))
        task = Task(
            title=item.get("title", "Unnamed task"),
            priority=item.get("priority", "medium"),
            owner=item.get("owner", ""),
            due_date=due_date,
            status="new",
            source_meeting_id=meeting.id,
        )
        db.session.add(task)

    db.session.commit()
    return analysis


@bp.route("/run/<int:meeting_id>", methods=["GET", "POST"])
def run_analysis(meeting_id: int):
    meeting = db.session.get(Meeting, meeting_id)
    if not meeting:
        flash("Meeting not found.", "error")
        return redirect(url_for("meetings.list_meetings"))

    profiles = db.session.query(AnalysisProfile).all()

    if request.method == "POST":
        profile_id = request.form.get("profile_id")
        profile = db.session.get(AnalysisProfile, int(profile_id)) if profile_id else None

        provider_name = current_app.config.get("ANALYSIS_PROVIDER", "mock")
        override = request.form.get("provider_override", "")
        if override in ("mock", "manual", "claude"):
            provider_name = override

        try:
            provider = get_provider(provider_name)
        except (ImportError, ValueError) as e:
            flash(f"Provider '{provider_name}' unavailable: {e}. Falling back to mock.", "warning")
            provider = get_provider("mock")

        prior_meetings = _find_prior_meetings(meeting)
        prior_dicts = _prior_meetings_to_dicts(prior_meetings)

        result = provider.analyze(
            transcript=meeting.transcript or "",
            profile_name=profile.name if profile else "general",
            profile_description=profile.description if profile else "",
            prior_meetings=prior_dicts if prior_dicts else None,
        )

        analysis = _persist_analysis(meeting, result, profile)
        flash("Analysis complete.", "success")
        return redirect(url_for("analysis.view_analysis", analysis_id=analysis.id))

    return render_template("analysis/run.html", meeting=meeting, profiles=profiles)


@bp.route("/<int:analysis_id>")
def view_analysis(analysis_id: int):
    analysis = db.session.get(MeetingAnalysis, analysis_id)
    if not analysis:
        flash("Analysis not found.", "error")
        return redirect(url_for("meetings.list_meetings"))

    prior_meetings = _find_prior_meetings(analysis.meeting)

    return render_template(
        "analysis/result.html",
        analysis=analysis,
        meeting=analysis.meeting,
        prior_meetings=prior_meetings,
    )


@bp.route("/compare/<int:meeting_id>")
def compare(meeting_id: int):
    meeting = db.session.get(Meeting, meeting_id)
    if not meeting:
        flash("Meeting not found.", "error")
        return redirect(url_for("meetings.list_meetings"))

    prior_meetings = _find_prior_meetings(meeting, limit=10)
    return render_template("analysis/compare.html", meeting=meeting, prior_meetings=prior_meetings)
