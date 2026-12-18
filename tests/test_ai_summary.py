import pytest

import ai_summary

COMPANY = {
    "company_name": "TEST LTD",
    "company_number": "12345678",
    "company_status": "active",
    "date_of_creation": "2000-01-01",
    "type": "ltd",
    "sic_codes": [],
}


class FakeBedrock:
    """Stands in for the Bedrock client, so tests never call AWS."""

    def __init__(self, text, stop_reason="end_turn"):
        self.text = text
        self.stop_reason = stop_reason

    def converse(self, **request):
        return {
            "stopReason": self.stop_reason,
            "output": {"message": {"content": [{"text": self.text}]}},
        }


@pytest.fixture(autouse=True)
def no_cache(monkeypatch):
    """Never read or write the real DynamoDB cache during tests."""
    monkeypatch.setattr(ai_summary, "cache", None)


def test_next_step_is_added_by_code(monkeypatch):
    monkeypatch.setattr(ai_summary, "client", FakeBedrock("TEST LTD is a private limited company. It is active."))
    summary = ai_summary.summarise(COMPANY, [])
    assert summary.endswith("No issues were found by the automated checks.")


def test_summary_without_company_name_is_rejected(monkeypatch):
    monkeypatch.setattr(ai_summary, "client", FakeBedrock("This company is safe."))
    with pytest.raises(ValueError):
        ai_summary.summarise(COMPANY, [])


def test_guardrail_block_raises_an_error(monkeypatch):
    monkeypatch.setattr(ai_summary, "client", FakeBedrock("Blocked", stop_reason="guardrail_intervened"))
    with pytest.raises(ValueError):
        ai_summary.summarise(COMPANY, [])