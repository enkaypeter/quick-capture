from app.extensions import db
from app.models.case import Case
from app.models.case_interaction import CaseInteraction
from app.models.user import User
from app.services.case_service import CaseService


def create_user(email="worker@example.com"):
    user = User(email=email, password="not-a-real-hash", first_name="Alex")
    db.session.add(user)
    db.session.commit()
    return user


def create_case(user, identifier="SOTS-0001", **fields):
    case = Case(identifier=identifier, user_id=user.id, **fields)
    db.session.add(case)
    db.session.commit()
    return case


def test_can_edit_interaction_note_and_outcome(app) -> None:
    # Arrange
    user = create_user()
    case = create_case(user)
    interaction = CaseInteraction(
        case_id=case.id,
        user_id=user.id,
        note_content="Test interaction note",
        outcome="Successful",
        location_w3w="table.chair.lamp",
        location_lat=53.4808,
        location_lng=-2.2426,
        draft=True,
    )
    db.session.add(interaction)
    db.session.commit()

    # Act
    CaseService().edit_interaction_note(
        case.id,
        interaction.id,
        "new interaction note content",
        "Unsuccessful",
    )

    # Assert
    db.session.expire_all()
    updated_interaction = db.session.get(CaseInteraction, interaction.id)
    assert updated_interaction is not None
    assert updated_interaction.note_content == "new interaction note content"
    assert updated_interaction.outcome == "Unsuccessful"
