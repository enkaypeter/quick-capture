"""SOTS-19: countable interaction outcomes."""

import csv
import io
import re
from datetime import UTC, datetime

import pytest

from app.extensions import db
from app.migrations import run_migrations
from app.models.case import Case
from app.models.case_interaction import (
    CaseInteraction,
    InteractionOutcome,
    InteractionOutcomeType,
)
from app.models.user import User
from app.services.case_service import CaseService
from app.services.retention_service import RetentionService
from conftest import csrf_token, register

T = InteractionOutcomeType


# --- helpers ----------------------------------------------------------------


def make_case(identifier="SOTS-TEST"):
    user = User.query.filter_by(email="worker@example.org").first()
    if not user:
        user = User(email="worker@example.org", first_name="Alex", password="x")
        db.session.add(user)
        db.session.flush()
    case = Case(identifier=identifier, user_id=user.id)
    db.session.add(case)
    db.session.commit()
    return case


def make_interaction():
    case = make_case()
    interaction = CaseInteraction(case_id=case.id, user_id=case.user_id)
    db.session.add(interaction)
    db.session.flush()
    return interaction


def add_outcome(interaction, outcome_type):
    interaction.outcomes.append(
        InteractionOutcome(outcome_type=outcome_type, label=T.LABELS[outcome_type])
    )


def record(case, outcome_types, notes=None):
    interaction, error = CaseService().add_interaction(
        case_id=case.id,
        user_id=case.user_id,
        outcome_types=outcome_types,
        outcome_notes=notes,
    )
    assert error is None
    return interaction


def report_row(label):
    rows = CaseService().outcome_counts()
    return next(row for row in rows if row["label"] == label)


def post_case(client):
    token = csrf_token(client, "/cases/new")
    client.post("/cases/new", data={"csrf_token": token, "full_name": "Jo Bloggs"})
    return Case.query.one()


# --- the list of outcomes ---------------------------------------------------


def test_there_are_eleven_outcomes_each_with_a_label():
    assert len(T.CHOICES) == 11
    assert len(set(T.CHOICES)) == 11
    assert set(T.CHOICES) == set(T.LABELS)


def test_housing_moves_are_not_tick_box_outcomes():
    """Temporarily/permanently housed come from housing history (SOTS-10).

    A tick box as well would count the same move twice.
    """
    for code in T.CHOICES:
        if code == T.APPOINTMENT_ATTENDED_HOUSING:
            continue  # an appointment about housing, not a move
        text = f"{code} {T.LABELS[code]}".lower()
        assert "housed" not in text
        assert "accommodation" not in text


# --- the model ---------------------------------------------------------------


def test_an_interaction_lists_its_outcomes(app):
    interaction = make_interaction()
    add_outcome(interaction, T.INTO_EMPLOYMENT)
    add_outcome(interaction, T.EUSS_APPLICATION_MADE)
    db.session.commit()

    saved = db.session.get(CaseInteraction, interaction.id)
    assert {o.outcome_type for o in saved.outcomes} == {
        "into_employment",
        "euss_application_made",
    }
    assert saved.outcomes.first().interaction is saved


def test_deleting_an_interaction_deletes_its_outcomes(app):
    interaction = make_interaction()
    add_outcome(interaction, T.SAFEGUARDING_INVOLVEMENT)
    db.session.commit()

    db.session.delete(interaction)
    db.session.commit()

    assert InteractionOutcome.query.count() == 0


# --- saving ------------------------------------------------------------------


def test_saving_stores_one_row_per_outcome_with_its_label(app):
    case = make_case()
    interaction = record(case, [T.INTO_EMPLOYMENT, T.APPOINTMENT_ATTENDED_FINANCIAL])

    rows = {o.outcome_type: o.label for o in interaction.outcomes}
    assert rows == {
        "into_employment": "Into employment",
        "appointment_attended_financial": "Appointment attended: financial",
    }


def test_unknown_and_duplicate_outcomes_are_dropped(app):
    case = make_case()
    interaction = record(
        case, [T.INTO_EMPLOYMENT, T.INTO_EMPLOYMENT, "temporarily_housed", "nonsense"]
    )

    assert [o.outcome_type for o in interaction.outcomes] == ["into_employment"]


def test_an_outcome_alone_is_enough_to_save(app):
    case = make_case()
    interaction = record(case, [T.ENGLISH_LESSONS_OR_COLLEGE])
    assert interaction.note_content is None


def test_outcome_notes_alone_are_enough_to_save(app):
    case = make_case()
    interaction = record(case, [], notes="Started volunteering")
    assert interaction.outcome_notes == "Started volunteering"


def test_an_empty_interaction_is_still_rejected(app):
    case = make_case()
    interaction, error = CaseService().add_interaction(
        case_id=case.id, user_id=case.user_id, outcome_types=["nonsense"], outcome_notes="  "
    )
    assert interaction is None
    assert "outcome" in error


# --- counting ----------------------------------------------------------------


def test_a_person_counts_once_per_outcome_however_often_it_is_recorded(app):
    case = make_case()
    record(case, [T.EUSS_APPLICATION_MADE])
    record(case, [T.EUSS_APPLICATION_MADE])

    row = report_row("EUSS application made")
    assert row["people"] == 1
    assert row["times"] == 2


def test_different_people_each_count(app):
    record(make_case("SOTS-A"), [T.INTO_EMPLOYMENT])
    record(make_case("SOTS-B"), [T.INTO_EMPLOYMENT])

    assert report_row("Into employment")["people"] == 2


def test_one_person_can_count_under_several_outcomes(app):
    case = make_case()
    record(case, [T.INTO_EMPLOYMENT, T.ENGLISH_LESSONS_OR_COLLEGE])

    assert report_row("Into employment")["people"] == 1
    assert report_row("English lessons or college")["people"] == 1


def test_appointment_total_counts_a_person_once_across_types(app):
    case = make_case()
    record(case, [T.APPOINTMENT_ATTENDED_MENTAL_HEALTH, T.APPOINTMENT_ATTENDED_HOUSING])

    total = report_row("Appointment attended (any)")
    assert total["people"] == 1
    assert total["times"] == 2
    assert report_row("Appointment attended: mental health")["people"] == 1
    assert report_row("Appointment attended: housing")["people"] == 1


def test_archived_cases_are_not_counted(app):
    case = make_case()
    record(case, [T.SAFEGUARDING_INVOLVEMENT])
    case.archived_at = datetime.now(UTC)
    db.session.commit()

    assert report_row("Safeguarding involvement")["people"] == 0


def test_every_outcome_has_a_report_row_even_with_no_data(app):
    labels = [row["label"] for row in CaseService().outcome_counts()]
    for code in T.OTHER_CHOICES:
        assert T.LABELS[code] in labels
    assert "Appointment attended (any)" in labels


# --- pages and export --------------------------------------------------------


def test_case_page_has_a_collapsed_outcome_section(client):
    register(client, "worker@example.org")
    case = post_case(client)

    page = client.get(f"/cases/{case.id}").get_data(as_text=True)

    opening = re.search(r'<details id="outcome-details"[^>]*>', page).group(0)
    assert " open" not in opening
    assert "<summary" in page and ">Outcome</summary>" in page
    for code in T.CHOICES:
        assert f'value="{code}"' in page
    assert 'name="outcome_notes"' in page
    assert ">Outcome notes</label>" in page
    assert 'name="outcome"' not in page


def test_ticked_outcomes_save_show_report_and_export(client):
    register(client, "worker@example.org")
    case = post_case(client)
    token = csrf_token(client, f"/cases/{case.id}")

    client.post(
        f"/cases/{case.id}/interactions",
        data={
            "csrf_token": token,
            "outcomes": [T.INTO_EMPLOYMENT, T.APPOINTMENT_ATTENDED_DRUG_AND_ALCOHOL],
            "outcome_notes": "Warehouse job, starts Monday",
        },
        follow_redirects=True,
    )

    assert InteractionOutcome.query.count() == 2

    detail = client.get(f"/cases/{case.id}").get_data(as_text=True)
    assert "Into employment" in detail
    assert "Outcome notes: Warehouse job, starts Monday" in detail

    report = client.get("/reports").get_data(as_text=True)
    assert 'id="outcome-report"' in report
    assert "Into employment" in report

    rows = list(csv.DictReader(io.StringIO(client.get("/reports/export.csv").get_data(as_text=True))))
    assert set(rows[0]["outcomes"].split("; ")) == {
        "Into employment",
        "Appointment attended: drug & alcohol",
    }
    assert rows[0]["outcome_notes"] == "Warehouse job, starts Monday"
    assert "outcome" not in rows[0]


# --- erasure -----------------------------------------------------------------


def test_purging_a_case_deletes_its_outcomes(app):
    case = make_case()
    record(case, [T.INTO_EMPLOYMENT])

    RetentionService(app.config["UPLOAD_FOLDER"]).destroy_case(case)

    assert InteractionOutcome.query.count() == 0


# --- migration ---------------------------------------------------------------


OLD_CASE_INTERACTIONS = """
    CREATE TABLE case_interactions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        case_id INTEGER NOT NULL,
        user_id INTEGER NOT NULL,
        occurred_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
        note_content TEXT,
        outcome VARCHAR(200),
        location_w3w VARCHAR(200),
        location_lat FLOAT,
        location_lng FLOAT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )
"""


@pytest.fixture()
def old_database(app):
    """A database as it was before SOTS-19: old column, no outcomes table."""
    db.session.execute(db.text("DROP TABLE interaction_outcomes"))
    db.session.execute(db.text("DROP TABLE case_interactions"))
    db.session.execute(db.text(OLD_CASE_INTERACTIONS))
    db.session.execute(db.text(
        "INSERT INTO case_interactions (case_id, user_id, outcome) "
        "VALUES (1, 1, 'GP attended')"
    ))
    db.session.commit()
    return app


def column_names(table):
    return [row[1] for row in db.session.execute(db.text(f"PRAGMA table_info({table})"))]


def test_migration_keeps_old_outcome_text_as_outcome_notes(old_database):
    run_migrations()

    assert "outcome_notes" in column_names("case_interactions")
    assert "outcome" not in column_names("case_interactions")
    assert db.session.execute(
        db.text("SELECT outcome_notes FROM case_interactions")
    ).scalar() == "GP attended"
    assert "outcome_type" in column_names("interaction_outcomes")


def test_migration_is_safe_to_run_twice(old_database):
    run_migrations()
    run_migrations()

    assert db.session.execute(
        db.text("SELECT outcome_notes FROM case_interactions")
    ).scalar() == "GP attended"
