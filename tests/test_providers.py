"""Tests for analysis providers."""

import pytest
from app.providers.mock import MockProvider
from app.providers.manual import ManualProvider
from app.providers.base import AnalysisResult


SAMPLE_TRANSCRIPT = """
Alice: Good morning. Let's review the budget.
Bob: I have the numbers. We're 10% over on contractor spend.
Alice: We need to cut that. Decision: freeze new contractor hires.
Bob: Agreed. I'll draft the memo.
"""


class TestMockProvider:
    def test_returns_analysis_result(self):
        provider = MockProvider()
        result = provider.analyze(SAMPLE_TRANSCRIPT, "executive_meeting", "Executive focus")
        assert isinstance(result, AnalysisResult)
        assert result.provider == "mock"

    def test_executive_summary_not_empty(self):
        provider = MockProvider()
        result = provider.analyze(SAMPLE_TRANSCRIPT, "executive_meeting", "")
        assert len(result.executive_summary) > 0

    def test_action_items_are_list(self):
        provider = MockProvider()
        result = provider.analyze(SAMPLE_TRANSCRIPT, "stakeholder_alignment", "")
        assert isinstance(result.action_items, list)
        for item in result.action_items:
            assert "title" in item
            assert "priority" in item

    def test_coaching_notes_have_required_keys(self):
        provider = MockProvider()
        result = provider.analyze(SAMPLE_TRANSCRIPT, "personal_debrief", "")
        for note in result.coaching_notes:
            assert "category" in note
            assert "note" in note
            assert "is_strength" in note

    def test_comparison_with_prior_meetings(self):
        provider = MockProvider()
        prior = [
            {"id": 1, "title": "Prior meeting", "date": "2026-03-01", "summary": "Old summary"},
        ]
        result = provider.analyze(SAMPLE_TRANSCRIPT, "executive_meeting", "", prior_meetings=prior)
        assert "prior_meetings_reviewed" in result.comparison_notes
        assert result.comparison_notes["prior_meetings_reviewed"] == 1

    def test_comparison_without_prior_meetings(self):
        provider = MockProvider()
        result = provider.analyze(SAMPLE_TRANSCRIPT, "executive_meeting", "", prior_meetings=None)
        assert "note" in result.comparison_notes

    def test_profile_fallback(self):
        provider = MockProvider()
        result = provider.analyze(SAMPLE_TRANSCRIPT, "unknown_profile", "")
        assert isinstance(result, AnalysisResult)

    def test_all_profiles(self):
        provider = MockProvider()
        for profile in ["executive_meeting", "stakeholder_alignment", "personal_debrief"]:
            result = provider.analyze(SAMPLE_TRANSCRIPT, profile, "")
            assert result.executive_summary


class TestManualProvider:
    def test_returns_scaffold(self):
        provider = ManualProvider()
        result = provider.analyze(SAMPLE_TRANSCRIPT, "executive_meeting", "")
        assert result.provider == "manual"
        assert "[Enter executive summary here]" in result.executive_summary

    def test_has_placeholder_action_items(self):
        provider = ManualProvider()
        result = provider.analyze(SAMPLE_TRANSCRIPT, "executive_meeting", "")
        assert len(result.action_items) > 0
        assert result.action_items[0]["title"].startswith("[")


class TestProviderFactory:
    def test_get_mock_provider(self):
        from app.providers import get_provider
        p = get_provider("mock")
        assert isinstance(p, MockProvider)

    def test_get_manual_provider(self):
        from app.providers import get_provider
        p = get_provider("manual")
        assert isinstance(p, ManualProvider)

    def test_unknown_provider_falls_back_to_mock(self):
        from app.providers import get_provider
        p = get_provider("nonexistent_provider")
        assert isinstance(p, MockProvider)
