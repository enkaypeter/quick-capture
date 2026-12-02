from app.models.case import Case
from app.models.case_interaction import (
    CaseInteraction,
    InteractionTag,
    InteractionTagType,
    LegacyInteractionTagType,
)

from conftest import csrf_token, register


def create_case(client):
    token = csrf_token(client, "/cases/new")
    response = client.post(
        "/cases/new",
        data={
            "csrf_token": token,
            "full_name": "Tag Options Person",
            "phone_number": "07123 456789",
            "location_w3w": "tagged.option.case",
            "notes": "Initial contact",
            "category": "non-caseload",
            "risk_rating": "amber",
            "current_situation": "rough_sleeping",
        },
        follow_redirects=False,
    )
    assert response.status_code in (302, 303)
    return Case.query.one()


def test_new_tags_are_the_only_quick_tag_options_shown_on_the_fe(client):
    register(client, "tag-options@example.org")
    case = create_case(client)

    detail = client.get(f"/cases/{case.id}")
    html = detail.get_data(as_text=True)

    assert detail.status_code == 200
    for tag_type, label in InteractionTagType.LABELS.items():
        assert f'value="{tag_type}"' in html
        assert label in html

    legacy_only_types = set(LegacyInteractionTagType.CHOICES) - set(InteractionTagType.CHOICES)
    for tag_type in legacy_only_types:
        assert f'value="{tag_type}"' not in html

    for label in (
        set(LegacyInteractionTagType.LABELS.values())
        - set(InteractionTagType.LABELS.values())
    ):
        assert label not in html


def test_legacy_tags_from_previous_submissions_still_load_and_display(client):
    register(client, "legacy-tags@example.org")
    case = create_case(client)
    token = csrf_token(client, f"/cases/{case.id}")

    response = client.post(
        f"/cases/{case.id}/interactions",
        data={
            "csrf_token": token,
            "tags": [
                LegacyInteractionTagType.SLEEPING_BAG,
                LegacyInteractionTagType.TAXI_BOOKED,
            ],
        },
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert CaseInteraction.query.count() == 1

    stored_tags = InteractionTag.query.all()
    assert {tag.tag_type for tag in stored_tags} == {
        LegacyInteractionTagType.SLEEPING_BAG,
        LegacyInteractionTagType.TAXI_BOOKED,
    }

    detail = client.get(f"/cases/{case.id}")
    html = detail.get_data(as_text=True)
    assert LegacyInteractionTagType.LABELS[LegacyInteractionTagType.SLEEPING_BAG] in html
    assert LegacyInteractionTagType.LABELS[LegacyInteractionTagType.TAXI_BOOKED] in html
