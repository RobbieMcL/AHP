"""Mock analysis provider — returns realistic pre-canned output."""

import random
from .base import BaseProvider, AnalysisResult


_EXEC_SUMMARIES = [
    "Productive executive session covering Q3 roadmap alignment and resource allocation. Key decisions reached on budget and headcount.",
    "Leadership sync focused on strategic priorities and risk mitigation. Strong consensus on go-to-market approach.",
    "Executive review of program status. Majority of milestones on track; two items flagged for escalation.",
]

_STAKEHOLDER_SUMMARIES = [
    "Stakeholder alignment meeting surfaced differing views on scope. Engineering and Product converged on MVP definition.",
    "Cross-functional sync revealed blockers in procurement and legal review. Action plan established with owners.",
    "External partner meeting resulted in agreed integration timeline. Open items around data governance remain.",
]

_DEBRIEF_SUMMARIES = [
    "Personal reflection session on recent client engagement. Identified patterns in meeting preparation and follow-up gaps.",
    "Post-project debrief revealing strengths in technical delivery, gaps in stakeholder communication.",
    "Weekly self-review. Strong output week; coaching opportunity around proactive risk flagging.",
]

_PROFILE_DATA = {
    "executive_meeting": {
        "summaries": _EXEC_SUMMARIES,
        "decisions": [
            "Approved Q3 headcount increase of 3 engineers",
            "Deferred international expansion to Q4",
            "Adopted new vendor for cloud infrastructure",
            "Promoted interim CTO to permanent role",
        ],
        "unresolved": [
            "Legal sign-off on partnership agreement still pending",
            "Board alignment needed on revised revenue targets",
            "M&A due diligence timeline unclear",
        ],
        "coaching": [
            {"category": "communication", "note": "Strong executive presence; consider pausing longer before responding to push-back.", "is_strength": False},
            {"category": "leadership", "note": "Effectively drove consensus in a contentious budget discussion.", "is_strength": True},
            {"category": "preparation", "note": "Data on competitor benchmarks was not available when asked — prepare supporting slides in advance.", "is_strength": False},
        ],
        "themes": ["budget", "headcount", "Q3 roadmap", "risk", "governance"],
    },
    "stakeholder_alignment": {
        "summaries": _STAKEHOLDER_SUMMARIES,
        "decisions": [
            "MVP scope locked: 5 features, 3 removed from v1",
            "Weekly sync cadence established between Engineering and Product",
            "Design sign-off moved earlier in the sprint cycle",
        ],
        "unresolved": [
            "Integration spec not yet approved by partner engineering team",
            "Data privacy review in progress — no ETA from legal",
            "UI accessibility standards need sign-off from compliance",
        ],
        "coaching": [
            {"category": "relationships", "note": "Built strong rapport with external partner lead; rapport opened door to honest scope conversation.", "is_strength": True},
            {"category": "communication", "note": "Tendency to over-explain technical constraints to non-technical stakeholders — practice plain-language summaries.", "is_strength": False},
            {"category": "follow_through", "note": "Three prior action items arrived without updates — establish a tracking habit before each meeting.", "is_strength": False},
        ],
        "themes": ["scope", "integration", "alignment", "blockers", "MVP"],
    },
    "personal_debrief": {
        "summaries": _DEBRIEF_SUMMARIES,
        "decisions": [
            "Will implement pre-meeting prep checklist starting next week",
            "Shifted weekly review to Friday afternoons",
            "Committed to 24h follow-up SLA on action items",
        ],
        "unresolved": [
            "Still unclear on best approach for difficult stakeholder relationship",
            "Decision on delegation approach deferred until Q3 review",
        ],
        "coaching": [
            {"category": "communication", "note": "Reflection shows clear thinking; articulate insights more concisely in live settings.", "is_strength": False},
            {"category": "preparation", "note": "Pre-meeting research is consistently thorough — this is a key strength to protect.", "is_strength": True},
            {"category": "follow_through", "note": "Identified pattern of strong meeting output but delayed written follow-up. Consider templating.", "is_strength": False},
            {"category": "leadership", "note": "Growing comfort with ambiguity — visible improvement vs prior quarter.", "is_strength": True},
        ],
        "themes": ["self-improvement", "habits", "delegation", "communication patterns"],
    },
}

_DEFAULT_DATA = _PROFILE_DATA["executive_meeting"]

_ACTION_TEMPLATES = [
    {"title": "Draft revised project charter", "priority": "high", "owner": "You", "due_days": 3},
    {"title": "Schedule follow-up with legal team", "priority": "medium", "owner": "You", "due_days": 5},
    {"title": "Share meeting notes with all participants", "priority": "low", "owner": "You", "due_days": 1},
    {"title": "Prepare data report for next review", "priority": "high", "owner": "You", "due_days": 7},
    {"title": "Confirm budget allocation with Finance", "priority": "high", "owner": "You", "due_days": 2},
    {"title": "Update roadmap doc with agreed changes", "priority": "medium", "owner": "You", "due_days": 4},
    {"title": "Review and approve design mockups", "priority": "medium", "owner": "You", "due_days": 6},
]

_COMPARISON_TEMPLATES = {
    "recurring_themes": [
        "Budget constraints have appeared in 3 of 4 recent meetings.",
        "Delivery timeline concerns recur across stakeholder reviews.",
        "Legal review blockers are a persistent theme.",
    ],
    "unresolved_repeated_issues": [
        "Integration spec approval has been deferred twice before.",
        "Headcount request first raised 6 weeks ago — still open.",
    ],
    "stakeholder_changes": [
        "Finance stakeholder stance has shifted from blocking to conditional approval.",
        "External partner lead is more aligned than in prior session.",
    ],
    "communication_weaknesses": [
        "Over-reliance on technical jargon when presenting to business audience — consistent pattern.",
        "Follow-up delays post-meeting noted in 2 of 3 prior comparable sessions.",
    ],
}


class MockProvider(BaseProvider):
    """Returns realistic mock analysis without any API calls."""

    @property
    def name(self) -> str:
        return "mock"

    def analyze(
        self,
        transcript: str,
        profile_name: str,
        profile_description: str,
        prior_meetings: list[dict] | None = None,
    ) -> AnalysisResult:
        data = _PROFILE_DATA.get(profile_name, _DEFAULT_DATA)

        summary = random.choice(data["summaries"])
        detailed = (
            f"{summary}\n\nDetailed analysis based on transcript review:\n\n"
            "The meeting covered several key areas requiring follow-up. "
            "Participants demonstrated varying levels of preparation. "
            "Key decisions were reached collaboratively with noted areas of tension resolved through structured discussion. "
            "Action items were assigned and timelines agreed upon for the majority of open items."
        )

        n_actions = random.randint(2, 4)
        action_items = []
        for tpl in random.sample(_ACTION_TEMPLATES, k=min(n_actions, len(_ACTION_TEMPLATES))):
            action_items.append({
                "title": tpl["title"],
                "priority": tpl["priority"],
                "owner": tpl["owner"],
                "due_days": tpl["due_days"],
            })

        n_decisions = random.randint(2, 3)
        decisions = random.sample(data["decisions"], k=min(n_decisions, len(data["decisions"])))

        n_unresolved = random.randint(1, 2)
        unresolved = random.sample(data["unresolved"], k=min(n_unresolved, len(data["unresolved"])))

        coaching = data["coaching"]

        n_themes = random.randint(2, 4)
        themes = random.sample(data["themes"], k=min(n_themes, len(data["themes"])))

        comparison: dict = {}
        if prior_meetings:
            comparison = {
                "prior_meetings_reviewed": len(prior_meetings),
                "recurring_themes": random.sample(
                    _COMPARISON_TEMPLATES["recurring_themes"],
                    k=min(2, len(_COMPARISON_TEMPLATES["recurring_themes"])),
                ),
                "unresolved_repeated_issues": random.sample(
                    _COMPARISON_TEMPLATES["unresolved_repeated_issues"],
                    k=min(1, len(_COMPARISON_TEMPLATES["unresolved_repeated_issues"])),
                ),
                "stakeholder_changes": random.sample(
                    _COMPARISON_TEMPLATES["stakeholder_changes"],
                    k=min(1, len(_COMPARISON_TEMPLATES["stakeholder_changes"])),
                ),
                "communication_weaknesses": random.sample(
                    _COMPARISON_TEMPLATES["communication_weaknesses"],
                    k=min(1, len(_COMPARISON_TEMPLATES["communication_weaknesses"])),
                ),
            }
        else:
            comparison = {"note": "No prior meetings found for comparison. Add more meetings to enable comparison insights."}

        return AnalysisResult(
            executive_summary=summary,
            detailed_summary=detailed,
            action_items=action_items,
            decisions=decisions,
            unresolved_issues=unresolved,
            coaching_notes=coaching,
            recurring_themes=themes,
            comparison_notes=comparison,
            raw_output="[Mock provider — no API call made]",
            provider="mock",
        )
