"""Analysis provider package."""

from .base import AnalysisResult, BaseProvider
from .mock import MockProvider
from .manual import ManualProvider


def get_provider(provider_name: str = "mock") -> BaseProvider:
    """Return the appropriate analysis provider."""
    providers = {
        "mock": MockProvider,
        "manual": ManualProvider,
    }

    try:
        from .claude_provider import ClaudeProvider
        providers["claude"] = ClaudeProvider
    except ImportError:
        pass

    cls = providers.get(provider_name, MockProvider)
    return cls()


__all__ = ["AnalysisResult", "BaseProvider", "MockProvider", "ManualProvider", "get_provider"]
