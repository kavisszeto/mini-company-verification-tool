from datetime import date, timedelta

import pytest

import main
from main import check_risks, normalise_company_number


@pytest.fixture
def valid_postcode(monkeypatch):
    """Pretend every postcode is valid, so tests never call postcodes.io."""
    monkeypatch.setattr(main, "is_valid_postcode", lambda postcode: True)


def make_company(**overrides):
    company = {
        "company_status": "active",
        "date_of_creation": "2000-01-01",
        "type": "ltd",
        "registered_office_address": {"postal_code": "AL7 1GA"},
    }
    company.update(overrides)
    return company


def test_numeric_number_is_padded():
    assert normalise_company_number("445790") == "00445790"


def test_spaces_are_removed_and_letters_uppercased():
    assert normalise_company_number("sc 123456") == "SC123456"


def test_invalid_input_is_rejected():
    assert normalise_company_number("00445790/officers") is None
    assert normalise_company_number("ABC") is None


def test_active_established_company_has_no_risks(valid_postcode):
    assert check_risks(make_company()) == []


def test_inactive_company_is_flagged(valid_postcode):
    risks = check_risks(make_company(company_status="liquidation"))
    assert any("not active" in risk for risk in risks)


def test_new_company_is_flagged(valid_postcode):
    recent = (date.today() - timedelta(days=30)).isoformat()
    risks = check_risks(make_company(date_of_creation=recent))
    assert any("less than 6 months" in risk for risk in risks)


def test_invalid_postcode_is_flagged(monkeypatch):
    monkeypatch.setattr(main, "is_valid_postcode", lambda postcode: False)
    risks = check_risks(make_company())
    assert any("Invalid postcode" in risk for risk in risks)


def test_missing_postcode_is_flagged():
    risks = check_risks(make_company(registered_office_address={}))
    assert "No registered office postcode" in risks


def test_overseas_company_skips_postcode_check(monkeypatch):
    def fail(postcode):
        raise AssertionError("The UK postcode check should be skipped")

    monkeypatch.setattr(main, "is_valid_postcode", fail)
    risks = check_risks(make_company(type="oversea-company", registered_office_address={}))
    assert risks == []