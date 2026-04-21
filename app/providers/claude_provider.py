"""Claude API analysis provider using Anthropic SDK."""

import json
import os

from .base import BaseProvider, AnalysisResult

try:
    import anthropic
    _ANTHROPIC_AVAILABLE = True
except ImportError:
    _ANTHROPIC_AVAILABLE = False


_SYSTEM_PROMPT = """You are an expert meeting intelligence analyst. Your role is to analyze meeting transcripts and produce structured, actionable insights.

Always respond with valid JSON matching the exact schema provided. Be specific, concise, and practical. Focus on what matters most for the user's growth and effectiveness."""

_ANALYSIS_PROMPT = """Analyze the following meeting transcript using the {profile_name} profile.

Profile description: {profile_description}

{prior_context}

TRANSCRIPT:
{transcript}

Return a JSON object with EXACTLY these fields:
{{
  "executive_summary": "2-3 sentence high-level summary",
  "detailed_summary": "comprehensive paragraph covering key discussions, tone, and outcomes",
  "action_items": [
    {{"title": "action item text", "priority": "low|medium|high|critical", "owner": "person name or You", "due_days": <integer days from now>}}
  ],
  "decisions": ["decision 1", "decision 2"],
  "unresolved_issues": ["issue 1", "issue 2"],
  "coaching_notes": [
    {{"category": "communication|leadership|preparation|follow_through|relationships|general", "note": "specific coaching observation", "is_strength": true|false}}
  ],
  "recurring_themes": ["theme 1", "theme 2"],
  "comparison_notes": {{
    "recurring_themes": ["..."],
    "unresolved_repeated_issues": ["..."],
    "stakeholder_changes": ["..."],
    "communication_weaknesses": ["..."],
    "prior_meetings_reviewed": <integer>
  }}
}}

Be honest and specific. Focus on patterns that will help the person improve."""


class ClaudeProvider(BaseProvider):
    """Uses the Anthropic Claude API for real analysis."""

    def __init__(self):
        if not _ANTHROPIC_AVAILABLE:
            raise ImportError("anthropic package not installed")
        api_key = os.environ.get("ANTHROPIC_API_KEY")
        if not api_key:
            raise ValueError("ANTHROPIC_API_KEY environment variable not set")
        self._client = anthropic.Anthropic(api_key=api_key)

    @property
    def name(self) -> str:
        return "claude"

    @property
    def is_available(self) -> bool:
        return _ANTHROPIC_AVAILABLE and bool(os.environ.get("ANTHROPIC_API_KEY"))

    def analyze(
        self,
        transcript: str,
        profile_name: str,
        profile_description: str,
        prior_meetings: list[dict] | None = None,
    ) -> AnalysisResult:
        prior_context = ""
        if prior_meetings:
            prior_context = f"PRIOR RELATED MEETINGS ({len(prior_meetings)} found):\n"
            for pm in prior_meetings[:5]:
                prior_context += f"- {pm.get('title', 'Untitled')} ({pm.get('date', 'unknown date')}): {pm.get('summary', 'no summary')}\n"
            prior_context += "\nUse these to identify recurring patterns and changes.\n"

        prompt = _ANALYSIS_PROMPT.format(
            profile_name=profile_name,
            profile_description=profile_description,
            prior_context=prior_context,
            transcript=transcript[:12000],  # cap to avoid token overrun
        )

        response = self._client.messages.create(
            model="claude-haiku-4-5-20251001",  # cheapest capable model
            max_tokens=2048,
            system=_SYSTEM_PROMPT,
            messages=[{"role": "user", "content": prompt}],
        )

        raw = response.content[0].text
        try:
            data = json.loads(raw)
        except json.JSONDecodeError:
            # Attempt to extract JSON block from markdown fence
            import re
            match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", raw, re.DOTALL)
            if match:
                data = json.loads(match.group(1))
            else:
                raise ValueError(f"Claude returned non-JSON response: {raw[:500]}")

        comparison = data.get("comparison_notes", {})
        if prior_meetings:
            comparison["prior_meetings_reviewed"] = len(prior_meetings)

        return AnalysisResult(
            executive_summary=data.get("executive_summary", ""),
            detailed_summary=data.get("detailed_summary", ""),
            action_items=data.get("action_items", []),
            decisions=data.get("decisions", []),
            unresolved_issues=data.get("unresolved_issues", []),
            coaching_notes=data.get("coaching_notes", []),
            recurring_themes=data.get("recurring_themes", []),
            comparison_notes=comparison,
            raw_output=raw,
            provider="claude",
        )
