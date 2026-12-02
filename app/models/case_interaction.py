from sqlalchemy.sql import func

from app.extensions import db


class InteractionTagType:
    WELFARE_CHECK = "welfare_check"
    HOME_VISIT = "home_visit"
    HOTEL_VISIT = "hotel_visit"
    FOOD_DRINK = "food_drink"
    WELFARE_ITEM_GIVEN = "welfare_item_given"
    INITIAL_ASSESSMENT_COMPLETED = "initial_assessment_completed"
    SIGNPOSTED = "signposted"
    REFERRAL_FORM_COMPLETED = "referral_form_completed"
    OTHER = "other"
    
    
    CHOICES = [
        WELFARE_CHECK,
        HOME_VISIT,
        HOTEL_VISIT,
        FOOD_DRINK,
        WELFARE_ITEM_GIVEN,
        INITIAL_ASSESSMENT_COMPLETED,
        SIGNPOSTED,
        REFERRAL_FORM_COMPLETED,
        OTHER
    ]
    
    LABELS = {
        WELFARE_CHECK: "Welfare check",
        HOME_VISIT: "Home visit",
        HOTEL_VISIT: "Hotel visit",
        FOOD_DRINK: "Food/drink provided",
        WELFARE_ITEM_GIVEN: "Welfare item given (taxi, bedding, sleeping bag)",
        INITIAL_ASSESSMENT_COMPLETED: "Initial assessment completed",
        SIGNPOSTED: "Signposted",
        REFERRAL_FORM_COMPLETED: "Referral form completed",
        OTHER: "Other",
    }

class LegacyInteractionTagType:
    WELFARE_CHECK = "welfare_check"
    FOOD_DRINK = "food_drink"
    SLEEPING_BAG = "sleeping_bag"
    TAXI_BOOKED = "taxi_booked"
    GP_SUPPORT = "gp_support"
    HOUSING_SUPPORT = "housing_support"
    BENEFITS_SUPPORT = "benefits_support"
    SIGNPOSTED = "signposted"
    MEDICATION_CHECK = "medication_check"
    OTHER = "other"

    CHOICES = [
        WELFARE_CHECK,
        FOOD_DRINK,
        SLEEPING_BAG,
        TAXI_BOOKED,
        GP_SUPPORT,
        HOUSING_SUPPORT,
        BENEFITS_SUPPORT,
        SIGNPOSTED,
        MEDICATION_CHECK,
        OTHER,
    ]

    LABELS = {
        WELFARE_CHECK: "Welfare check",
        FOOD_DRINK: "Food/drink provided",
        SLEEPING_BAG: "Sleeping bag provided",
        TAXI_BOOKED: "Taxi booked",
        GP_SUPPORT: "GP support",
        HOUSING_SUPPORT: "Housing support",
        BENEFITS_SUPPORT: "Benefits support",
        SIGNPOSTED: "Signposted",
        MEDICATION_CHECK: "Medication check",
        OTHER: "Other",
    }

ALL_TAG_CHOICES = set(InteractionTagType.CHOICES + LegacyInteractionTagType.CHOICES)
ALL_TAG_LABELS = {**InteractionTagType.LABELS, **LegacyInteractionTagType.LABELS}

class CaseInteraction(db.Model):
    __tablename__ = "case_interactions"

    id = db.Column(db.Integer, primary_key=True)
    case_id = db.Column(db.Integer, db.ForeignKey("cases.id"), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    occurred_at = db.Column(db.DateTime(timezone=True), default=func.now(), nullable=False)
    note_content = db.Column(db.Text, nullable=True)
    outcome = db.Column(db.String(200), nullable=True)
    location_w3w = db.Column(db.String(200), nullable=True)
    location_lat = db.Column(db.Float, nullable=True)
    location_lng = db.Column(db.Float, nullable=True)
    created_at = db.Column(db.DateTime(timezone=True), default=func.now())

    worker = db.relationship("User", lazy="select")
    tags = db.relationship(
        "InteractionTag",
        backref="interaction",
        lazy="dynamic",
        cascade="all, delete-orphan",
    )
    attachments = db.relationship(
        "CaseAttachment",
        backref="interaction",
        lazy="dynamic",
    )


class InteractionTag(db.Model):
    __tablename__ = "interaction_tags"

    id = db.Column(db.Integer, primary_key=True)
    interaction_id = db.Column(db.Integer, db.ForeignKey("case_interactions.id"), nullable=False)
    tag_type = db.Column(db.String(50), nullable=False)
    label = db.Column(db.String(200), nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), default=func.now())
