"""Base class and result type for analysis providers."""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any


@dataclass
class AnalysisResult:
    executive_summary: str = ""
    detailed_summary: str = ""
    action_items: list[dict[str, Any]] = field(default_factory=list)
    decisions: list[str] = field(default_factory=list)
    unresolved_issues: list[str] = field(default_factory=list)
    coaching_notes: list[dict[str, Any]] = field(default_factory=list)
    recurring_themes: list[str] = field(default_factory=list)
    comparison_notes: dict[str, Any] = field(default_factory=dict)
    raw_output: str = ""
    provider: str = "base"


class BaseProvider(ABC):
    """Abstract base for all analysis providers."""

    @abstractmethod
    def analyze(
        self,
        transcript: str,
        profile_name: str,
        profile_description: str,
        prior_meetings: list[dict] | None = None,
    ) -> AnalysisResult:
        """Analyze a transcript and return structured results."""
        ...

    @property
    @abstractmethod
    def name(self) -> str:
        """Provider identifier."""
        ...

    @property
    def is_available(self) -> bool:
        """Return True if this provider can produce real analysis."""
        return True
