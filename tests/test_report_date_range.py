"""SOTS-20: pick a date range on the reports page and CSV export."""

from datetime import UTC, date, datetime

import pytest

from app.extensions import db
from app.models.case import Case
from app.models.case_interaction import CaseInteraction, InteractionTag, InteractionTagType
from app.models.user import User
from app.services.access_log_service import AccessAction
from app.models.access_log import AccessLog
from app.services.case_service import CaseService
from app.services.report_range import parse_report_range

from conftest import csrf_token, register


TODAY = date(2026, 12, 2)


# --- parsing ---------------------------------------------------------------


def test_default_range_is_all_time():
    report_range = parse_report_range({}, today=TODAY)

    assert report_range.key == "all_time"
    assert report_range.start is None and report_range.end is None
    assert report_range.csv_filename == "sots-report-all-time.csv"
    assert report_range.query == {}


def test_this_month_covers_the_whole_calendar_month():
    report_range = parse_report_range({"range": "this_month"}, today=TODAY)

    assert report_range.date_from == date(2026, 12, 1)
    assert report_range.date_to == date(2026, 12, 31)
    assert report_range.end == datetime(2027, 1, 1, tzinfo=UTC)


def test_last_month_covers_the_previous_calendar_month():
    report_range = parse_report_range({"range": "last_month"}, today=TODAY)

    assert report_range.date_from == date(2026, 11, 1)
    assert report_range.date_to == date(2026, 11, 30)


def test_last_month_in_january_is_december_of_the_previous_year():
    report_range = parse_report_range({"range": "last_month"}, today=date(2027, 1, 15))

    assert report_range.date_from == date(2026, 12, 1)
    assert report_range.date_to == date(2026, 12, 31)


def test_this_month_handles_a_leap_february():
    report_range = parse_report_range({"range": "this_month"}, today=date(2028, 2, 10))

    assert report_range.date_to == date(2028, 2, 29)


def test_last_12_months_is_365_days_ending_today():
    report_range = parse_report_range({"range": "last_12_months"}, today=TODAY)

    assert report_range.date_to == TODAY
    assert (report_range.date_to - report_range.date_from).days == 364


def test_custom_range_includes_the_end_date():
    report_range = parse_report_range({"from": "2026-11-01", "to": "2026-11-30"}, today=TODAY)

    assert report_range.key == "custom"
    assert report_range.start == datetime(2026, 11, 1, tzinfo=UTC)
    assert report_range.end == datetime(2026, 12, 1, tzinfo=UTC)
    assert report_range.csv_filename == "sots-report-2026-11-01_to_2026-11-30.csv"
    assert report_range.query == {"from": "2026-11-01", "to": "2026-11-30"}


@pytest.mark.parametrize(
    "args",
    [
        {"from": "2026-11-01"},
        {"to": "2026-11-30"},
        {"from": "not-a-date", "to": "2026-11-30"},
        {"from": "2026-02-30", "to": "2026-03-01"},
        {"from": "2026-11-30", "to": "2026-11-01"},
        {"range": "forever"},
    ],
)
def test_bad_ranges_are_rejected(args):
    with pytest.raises(ValueError):
        parse_report_range(args, today=TODAY)


# --- counts and CSV --------------------------------------------------------


def _seed_interactions(client):
    """Three interactions either side of November 2026, each with its own tag."""
    register(client, "worker@example.org")
    token = csrf_token(client, "/cases/new")
    client.post("/cases/new", data={"csrf_token": token, "full_name": "Jo Bloggs"})
    case = Case.query.one()
    user = User.query.filter_by(email="worker@example.org").one()

    rows = [
        (datetime(2026, 10, 31, 23, 59, tzinfo=UTC), "October outcome", InteractionTagType.FOOD_DRINK),
        (datetime(2026, 11, 15, 12, 0, tzinfo=UTC), "November outcome", InteractionTagType.WELFARE_CHECK),
        (datetime(2026, 12, 1, 0, 0, tzinfo=UTC), "December outcome", InteractionTagType.SLEEPING_BAG),
    ]
    for when, outcome, tag in rows:
        interaction = CaseInteraction(
            case_id=case.id, user_id=user.id, occurred_at=when, outcome=outcome
        )
        db.session.add(interaction)
        db.session.flush()
        db.session.add(
            InteractionTag(
                interaction_id=interaction.id,
                tag_type=tag,
                label=InteractionTagType.LABELS[tag],
            )
        )
    db.session.commit()


def test_summary_counts_only_interactions_and_tags_in_the_range(client):
    _seed_interactions(client)

    november = parse_report_range({"from": "2026-11-01", "to": "2026-11-30"}, today=TODAY)
    summary = CaseService().reporting_summary(november)

    assert summary["total_interactions"] == 1
    assert summary["tag_counts"] == {"Welfare check": 1}
    # Case counts describe active cases today, so the range does not change them.
    assert summary["total_cases"] == 1


def test_summary_without_a_range_counts_everything(client):
    _seed_interactions(client)

    summary = CaseService().reporting_summary()

    assert summary["total_interactions"] == 3
    assert sum(summary["tag_counts"].values()) == 3


def test_reports_page_shows_only_tags_from_the_chosen_dates(client):
    _seed_interactions(client)

    page = client.get("/reports?from=2026-11-01&to=2026-11-30").get_data(as_text=True)

    assert "Welfare check" in page
    assert "Food/drink provided" not in page
    assert "Sleeping bag provided" not in page
    assert "1 Nov 2026 to 30 Nov 2026" in page
    heading = page.split("<h1", 1)[1].split("</h1>", 1)[0]
    assert "1 Nov 2026 to 30 Nov 2026" in heading


def test_reports_page_defaults_to_all_time(client):
    _seed_interactions(client)

    page = client.get("/reports").get_data(as_text=True)

    assert "<h1" in page and "Reports" in page
    assert "All time" in page
    assert "Welfare check" in page
    assert "Food/drink provided" in page
    assert "Sleeping bag provided" in page


def test_reports_page_offers_the_presets_and_a_custom_form(client):
    register(client, "worker@example.org")

    page = client.get("/reports").get_data(as_text=True)

    for label in ("This month", "Last month", "Last 12 months", "All time"):
        assert label in page
    assert 'name="from"' in page
    assert 'name="to"' in page


def test_export_link_keeps_the_chosen_range(client):
    register(client, "worker@example.org")

    custom = client.get("/reports?from=2026-11-01&to=2026-11-30").get_data(as_text=True)
    preset = client.get("/reports?range=last_month").get_data(as_text=True)

    assert "/reports/export.csv?from=2026-11-01&amp;to=2026-11-30" in custom
    assert "/reports/export.csv?range=last_month" in preset


def test_bad_dates_on_the_page_show_a_message_and_fall_back_to_all_time(client):
    _seed_interactions(client)

    response = client.get("/reports?from=2026-11-30&to=2026-11-01")
    page = response.get_data(as_text=True)

    assert response.status_code == 200
    assert "start date must be on or before the end date" in page
    assert "Showing all time instead" in page
    assert "Food/drink provided" in page


def test_csv_export_only_contains_interactions_in_the_range(client):
    _seed_interactions(client)

    response = client.get("/reports/export.csv?from=2026-11-01&to=2026-11-30")
    body = response.get_data(as_text=True)

    assert response.status_code == 200
    assert "November outcome" in body
    assert "October outcome" not in body
    assert "December outcome" not in body
    assert (
        "filename=sots-report-2026-11-01_to_2026-11-30.csv"
        in response.headers["Content-Disposition"]
    )


def test_csv_export_without_a_range_is_unchanged(client):
    _seed_interactions(client)

    response = client.get("/reports/export.csv")
    body = response.get_data(as_text=True)

    assert "October outcome" in body
    assert "November outcome" in body
    assert "December outcome" in body
    assert "filename=sots-report-all-time.csv" in response.headers["Content-Disposition"]


def test_csv_export_with_bad_dates_is_refused_and_not_logged(client):
    _seed_interactions(client)

    response = client.get("/reports/export.csv?from=2026-11-30&to=2026-11-01")

    assert response.status_code == 400
    assert "October outcome" not in response.get_data(as_text=True)
    assert AccessLog.query.filter_by(action=AccessAction.EXPORTED_REPORT).count() == 0


def test_csv_export_with_a_range_is_still_recorded(client):
    register(client, "worker@example.org")

    client.get("/reports/export.csv?range=this_month")

    assert AccessLog.query.filter_by(action=AccessAction.EXPORTED_REPORT).count() == 1
