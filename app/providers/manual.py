"""Manual analysis provider — returns empty scaffolding for human completion."""

from .base import BaseProvider, AnalysisResult


class ManualProvider(BaseProvider):
    """Produces a blank analysis scaffold for the user to fill in manually."""

    @property
    def name(self) -> str:
        return "manual"

    def analyze(
        self,
        transcript: str,
        profile_name: str,
        profile_description: str,
        prior_meetings: list[dict] | None = None,
    ) -> AnalysisResult:
        return AnalysisResult(
            executive_summary="[Enter executive summary here]",
            detailed_summary="[Enter detailed summary here]",
            action_items=[
                {"title": "[Action item 1]", "priority": "medium", "owner": "You", "due_days": 7},
            ],
            decisions=["[Decision 1]", "[Decision 2]"],
            unresolved_issues=["[Unresolved issue 1]"],
            coaching_notes=[
                {"category": "communication", "note": "[Add coaching note]", "is_strength": False},
            ],
            recurring_themes=["[Theme 1]", "[Theme 2]"],
            comparison_notes={"note": "Manual mode — populate comparison insights manually."},
            raw_output="[Manual provider — no analysis performed]",
            provider="manual",
        )
