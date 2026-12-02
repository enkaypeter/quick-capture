from datetime import datetime

from app.extensions import db
from app.migrations import run_migrations
from app.models.case import Case
from app.models.case_situation_history import CaseSituationHistory
from app.models.user import User
from app.services.case_service import CaseService
from app.services.retention_service import RetentionService


def create_case(situation):
    worker = User.query.first()
    case, error = CaseService().create_case(
        user_id=worker.id,
        full_name="Fictional Test Case",
        current_situation=situation,
    )
    assert error is None
    return case, worker


def history_for(case_id):
    return CaseSituationHistory.query.filter_by(case_id=case_id).order_by(
        CaseSituationHistory.id
    ).all()


def test_creation_records_initial_situation(app):
    case, worker = create_case("rough_sleeping")
    entry, = history_for(case.id)

    assert case.current_situation == entry.new_situation == "rough_sleeping"
    assert entry.changed_by_user_id == worker.id
    assert entry.changed_at is not None

    case_without_situation, _ = create_case(None)
    assert history_for(case_without_situation.id) == []


def test_change_and_clear_append_history(app):
    case, worker = create_case("rough_sleeping")
    service = CaseService()

    for situation, expected in [("temporary_accommodation", "temporary_accommodation"), ("", None)]:
        updated, error = service.update_case_fields(case, worker.id, current_situation=situation)
        assert error is None
        assert updated.current_situation == expected

    entries = history_for(case.id)
    assert [entry.new_situation for entry in entries] == [
        "rough_sleeping", "temporary_accommodation", None
    ]
    assert all(entry.changed_by_user_id == worker.id for entry in entries)


def test_unchanged_situation_does_not_append_history(app):
    case, worker = create_case("rough_sleeping")
    updated, error = CaseService().update_case_fields(
        case, worker.id, age=42, current_situation=" rough_sleeping "
    )

    assert error is None
    assert updated.age == 42
    assert len(history_for(case.id)) == 1


def test_migration_backfills_legacy_cases_once(app):
    worker = User.query.first()
    created_at = datetime(2025, 3, 12, 9, 15)
    legacy = Case(
        identifier="LEGACY-001", user_id=worker.id,
        current_situation="housed", created_at=created_at,
    )
    empty = Case(identifier="LEGACY-002", user_id=worker.id)
    db.session.add_all([legacy, empty])
    db.session.commit()
    CaseSituationHistory.__table__.drop(db.engine)

    run_migrations()
    run_migrations()

    entry, = history_for(legacy.id)
    assert entry.new_situation == "housed"
    assert entry.changed_at == created_at
    assert entry.changed_by_user_id is None
    assert history_for(empty.id) == []


def test_case_purge_removes_situation_history(app):
    case, _ = create_case("rough_sleeping")
    case_id = case.id

    RetentionService(app.config["UPLOAD_FOLDER"]).purge_case(case, reason="test")

    assert history_for(case_id) == []
