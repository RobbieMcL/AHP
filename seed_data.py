"""Seed the database with sample data and run analysis on all sample meetings."""

import json
import os
import sys
from datetime import date, datetime

# Ensure app is importable from project root
sys.path.insert(0, os.path.dirname(__file__))

from app import create_app
from app.models import db, Meeting, Person, MeetingPerson, Task, AnalysisProfile, Theme, MeetingTheme


def _read_transcript(filename: str) -> str:
    path = os.path.join(os.path.dirname(__file__), "data", "sample_transcripts", filename)
    with open(path) as f:
        return f.read()


def seed_profiles(app):
    with app.app_context():
        profiles = [
            {
                "name": "executive_meeting",
                "display_name": "Executive Meeting",
                "description": "Focus on strategic decisions, resource allocation, risk, and leadership alignment.",
                "focus_areas": json.dumps(["strategic decisions", "budget", "headcount", "risk", "executive presence"]),
                "system_prompt_hint": "Prioritize decisions and unresolved blockers. Coaching should focus on executive presence and influence.",
            },
            {
                "name": "stakeholder_alignment",
                "display_name": "Stakeholder Alignment",
                "description": "Focus on scope agreement, cross-functional blockers, and relationship dynamics.",
                "focus_areas": json.dumps(["scope", "blockers", "stakeholder dynamics", "commitments", "integration"]),
                "system_prompt_hint": "Highlight where stakeholders are aligned vs misaligned. Surface implicit commitments.",
            },
            {
                "name": "personal_debrief",
                "display_name": "Personal Debrief",
                "description": "Reflective analysis of your own performance, communication, and growth patterns.",
                "focus_areas": json.dumps(["self-reflection", "communication patterns", "habits", "growth", "action follow-through"]),
                "system_prompt_hint": "Focus heavily on coaching notes. Be specific about behavioral patterns observed.",
            },
        ]
        for p in profiles:
            if not db.session.query(AnalysisProfile).filter_by(name=p["name"]).first():
                db.session.add(AnalysisProfile(**p))
        db.session.commit()
        print("✓ Seeded analysis profiles")


def seed_people(app):
    with app.app_context():
        people_data = [
            {"name": "Sarah Chen", "role": "CEO", "organization": "Your Company"},
            {"name": "Marcus Webb", "role": "CTO", "organization": "Your Company"},
            {"name": "Priya Nair", "role": "CFO", "organization": "Your Company"},
            {"name": "James Okafor", "role": "VP Product", "organization": "Your Company"},
            {"name": "Anika Rossi", "role": "Lead Designer", "organization": "Your Company"},
            {"name": "Tom Burke", "role": "Engineering Manager", "organization": "Your Company"},
            {"name": "Rachel Kim", "role": "Product Manager", "organization": "Your Company"},
        ]
        for pd in people_data:
            if not db.session.query(Person).filter_by(name=pd["name"]).first():
                db.session.add(Person(**pd))
        db.session.commit()
        print("✓ Seeded people/stakeholders")


def _get_or_create_person(name: str) -> Person:
    p = db.session.query(Person).filter_by(name=name).first()
    if not p:
        p = Person(name=name)
        db.session.add(p)
        db.session.flush()
    return p


def seed_meetings(app):
    with app.app_context():
        meetings_data = [
            {
                "title": "Q2 Review Executive Session",
                "meeting_date": date(2026, 3, 10),
                "meeting_type": "executive_meeting",
                "project": "Q2 Retrospective",
                "transcript_file": "prior_exec_q2_review.txt",
                "tags": "exec,Q2,retrospective,headcount,budget",
                "participants": ["Sarah Chen", "Marcus Webb", "Priya Nair", "James Okafor"],
            },
            {
                "title": "Product-Engineering Stakeholder Alignment",
                "meeting_date": date(2026, 4, 7),
                "meeting_type": "stakeholder_alignment",
                "project": "Mobile Redesign",
                "transcript_file": "stakeholder_alignment.txt",
                "tags": "mobile,scope,design,product-engineering",
                "participants": ["James Okafor", "Anika Rossi", "Tom Burke", "Rachel Kim"],
            },
            {
                "title": "Q3 Planning Executive Session",
                "meeting_date": date(2026, 4, 14),
                "meeting_type": "executive_meeting",
                "project": "Q3 Planning",
                "transcript_file": "exec_q3_planning.txt",
                "tags": "exec,Q3,planning,headcount,budget,SSO,mobile",
                "participants": ["Sarah Chen", "Marcus Webb", "Priya Nair", "James Okafor"],
            },
            {
                "title": "Personal Weekly Debrief — Week of Apr 14",
                "meeting_date": date(2026, 4, 18),
                "meeting_type": "personal_debrief",
                "project": "Self-Development",
                "transcript_file": "personal_debrief.txt",
                "tags": "debrief,self-reflection,communication,follow-through",
                "participants": [],
            },
        ]

        created = 0
        for md in meetings_data:
            if db.session.query(Meeting).filter_by(title=md["title"]).first():
                continue
            transcript = _read_transcript(md["transcript_file"])
            meeting = Meeting(
                title=md["title"],
                meeting_date=md["meeting_date"],
                meeting_type=md["meeting_type"],
                project=md["project"],
                transcript=transcript,
                tags=md["tags"],
            )
            db.session.add(meeting)
            db.session.flush()

            for name in md["participants"]:
                person = _get_or_create_person(name)
                db.session.add(MeetingPerson(meeting_id=meeting.id, person_id=person.id))

            created += 1

        db.session.commit()
        print(f"✓ Seeded {created} meetings")


def seed_tasks(app):
    with app.app_context():
        # Find Q3 planning meeting for source reference
        q3_meeting = db.session.query(Meeting).filter_by(title="Q3 Planning Executive Session").first()
        alignment_meeting = db.session.query(Meeting).filter_by(title="Product-Engineering Stakeholder Alignment").first()

        tasks_data = [
            {
                "title": "Get contractor PO authorization from Priya",
                "description": "Priya agreed to send PO authorization before noon on 2026-04-14.",
                "priority": "high",
                "owner": "You",
                "due_date": date(2026, 4, 15),
                "status": "open",
                "source_meeting_id": q3_meeting.id if q3_meeting else None,
            },
            {
                "title": "Start contractor search for SSO sprint",
                "description": "Need to find senior engineer contractor for SSO project. Lead time is 3-4 weeks.",
                "priority": "high",
                "owner": "You",
                "due_date": date(2026, 4, 21),
                "status": "open",
                "source_meeting_id": q3_meeting.id if q3_meeting else None,
            },
            {
                "title": "Fix on-call rotation structure",
                "description": "Burnout risk flagged by Marcus. Proposed rotation structure due to Sarah by end of April.",
                "priority": "high",
                "owner": "You",
                "due_date": date(2026, 4, 30),
                "status": "in_progress",
                "source_meeting_id": q3_meeting.id if q3_meeting else None,
            },
            {
                "title": "Book accessibility audit vendor",
                "description": "Anika to send engagement request. $12K, 4-week lead time. James approved.",
                "priority": "critical",
                "owner": "Anika Rossi",
                "due_date": date(2026, 4, 8),
                "status": "done",
                "source_meeting_id": alignment_meeting.id if alignment_meeting else None,
            },
            {
                "title": "Update PRD with locked v1 scope",
                "description": "Rachel to update PRD: home screen, navigation, push notifications, accessibility. Cut offline mode and social sharing from v1.",
                "priority": "high",
                "owner": "Rachel Kim",
                "due_date": date(2026, 4, 8),
                "status": "done",
                "source_meeting_id": alignment_meeting.id if alignment_meeting else None,
            },
            {
                "title": "Revise mobile timeline estimate",
                "description": "Tom to revise timeline assuming Anika is 100% on mobile for Q3.",
                "priority": "medium",
                "owner": "Tom Burke",
                "due_date": date(2026, 4, 11),
                "status": "open",
                "source_meeting_id": alignment_meeting.id if alignment_meeting else None,
            },
            {
                "title": "Send follow-up email confirming v1 scope to mobile team",
                "description": "Promised in stakeholder alignment meeting.",
                "priority": "medium",
                "owner": "You",
                "due_date": date(2026, 4, 19),
                "status": "new",
                "source_meeting_id": alignment_meeting.id if alignment_meeting else None,
            },
            {
                "title": "Prepare pre-meeting brief for next exec session",
                "description": "Build habit of pre-meeting prep call or brief. Flagged in personal debrief.",
                "priority": "medium",
                "owner": "You",
                "due_date": date(2026, 4, 25),
                "status": "new",
                "source_meeting_id": None,
            },
        ]

        created = 0
        for td in tasks_data:
            if not db.session.query(Task).filter_by(title=td["title"]).first():
                db.session.add(Task(**td))
                created += 1
        db.session.commit()
        print(f"✓ Seeded {created} tasks")


def seed_themes(app):
    with app.app_context():
        themes_data = [
            ("headcount", 3),
            ("budget", 3),
            ("mobile redesign", 2),
            ("SSO", 2),
            ("on-call burnout", 2),
            ("design capacity", 2),
            ("contractor", 2),
            ("Q3 planning", 2),
            ("follow-through", 1),
            ("stakeholder alignment", 1),
        ]
        for name, count in themes_data:
            if not db.session.query(Theme).filter_by(name=name).first():
                db.session.add(Theme(
                    name=name,
                    occurrence_count=count,
                    first_seen=datetime(2026, 3, 10),
                    last_seen=datetime(2026, 4, 18),
                ))
        db.session.commit()
        print("✓ Seeded themes")


def run_sample_analysis(app):
    """Run mock analysis on all meetings that don't have one yet."""
    with app.app_context():
        from app.providers import get_provider
        from app.routes.analysis import _find_prior_meetings, _prior_meetings_to_dicts, _persist_analysis

        provider = get_provider("mock")
        profiles_by_name = {p.name: p for p in db.session.query(AnalysisProfile).all()}

        meetings = db.session.query(Meeting).order_by(Meeting.meeting_date).all()
        analyzed = 0
        for meeting in meetings:
            if meeting.latest_analysis:
                continue
            profile = profiles_by_name.get(meeting.meeting_type)
            prior = _find_prior_meetings(meeting)
            prior_dicts = _prior_meetings_to_dicts(prior)

            result = provider.analyze(
                transcript=meeting.transcript or "",
                profile_name=profile.name if profile else "general",
                profile_description=profile.description if profile else "",
                prior_meetings=prior_dicts if prior_dicts else None,
            )
            _persist_analysis(meeting, result, profile)
            analyzed += 1

        print(f"✓ Ran mock analysis on {analyzed} meetings")


def main():
    from dotenv import load_dotenv
    load_dotenv()

    app = create_app()
    with app.app_context():
        db.create_all()

    print("Seeding database...")
    seed_profiles(app)
    seed_people(app)
    seed_meetings(app)
    seed_tasks(app)
    seed_themes(app)
    run_sample_analysis(app)
    print("\nSeed complete. Run: python run.py")


if __name__ == "__main__":
    main()
