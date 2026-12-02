from sqlalchemy.sql import func

from app.extensions import db


class InteractionTagType:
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


class InteractionOutcomeType:
    """Countable outcomes of an interaction (SOTS-19).

    Temporarily and permanently housed are deliberately absent: they come from
    housing history (SOTS-10), and a tick box here would count them twice.
    """

    # Appointment attended
    APPOINTMENT_ATTENDED_MENTAL_HEALTH = "appointment_attended_mental_health"
    APPOINTMENT_ATTENDED_PHYSICAL_HEALTH = "appointment_attended_physical_health"
    APPOINTMENT_ATTENDED_HOUSING = "appointment_attended_housing"
    APPOINTMENT_ATTENDED_FINANCIAL = "appointment_attended_financial"
    APPOINTMENT_ATTENDED_DRUG_AND_ALCOHOL = "appointment_attended_drug_and_alcohol"

    # Other outcomes
    SAFEGUARDING_INVOLVEMENT = "safeguarding_involvement"
    EUSS_APPLICATION_MADE = "euss_application_made"
    EUSS_SETTLED_STATUS_GRANTED = "euss_settled_status_granted"
    EUSS_PRE_SETTLED_STATUS_GRANTED = "euss_pre_settled_status_granted"
    ENGLISH_LESSONS_OR_COLLEGE = "english_lessons_or_college"
    INTO_EMPLOYMENT = "into_employment"

    APPOINTMENT_ATTENDED_CHOICES = [
        APPOINTMENT_ATTENDED_MENTAL_HEALTH,
        APPOINTMENT_ATTENDED_PHYSICAL_HEALTH,
        APPOINTMENT_ATTENDED_HOUSING,
        APPOINTMENT_ATTENDED_FINANCIAL,
        APPOINTMENT_ATTENDED_DRUG_AND_ALCOHOL,
    ]

    OTHER_CHOICES = [
        SAFEGUARDING_INVOLVEMENT,
        EUSS_APPLICATION_MADE,
        EUSS_SETTLED_STATUS_GRANTED,
        EUSS_PRE_SETTLED_STATUS_GRANTED,
        ENGLISH_LESSONS_OR_COLLEGE,
        INTO_EMPLOYMENT,
    ]

    CHOICES = APPOINTMENT_ATTENDED_CHOICES + OTHER_CHOICES

    LABELS = {
        APPOINTMENT_ATTENDED_MENTAL_HEALTH: "Appointment attended: mental health",
        APPOINTMENT_ATTENDED_PHYSICAL_HEALTH: "Appointment attended: physical health",
        APPOINTMENT_ATTENDED_HOUSING: "Appointment attended: housing",
        APPOINTMENT_ATTENDED_FINANCIAL: "Appointment attended: financial",
        APPOINTMENT_ATTENDED_DRUG_AND_ALCOHOL: "Appointment attended: drug & alcohol",
        SAFEGUARDING_INVOLVEMENT: "Safeguarding involvement",
        EUSS_APPLICATION_MADE: "EUSS application made",
        EUSS_SETTLED_STATUS_GRANTED: "EUSS settled status granted",
        EUSS_PRE_SETTLED_STATUS_GRANTED: "EUSS pre-settled status granted",
        ENGLISH_LESSONS_OR_COLLEGE: "English lessons or college",
        INTO_EMPLOYMENT: "Into employment",
    }


class CaseInteraction(db.Model):
    __tablename__ = "case_interactions"

    id = db.Column(db.Integer, primary_key=True)
    case_id = db.Column(db.Integer, db.ForeignKey("cases.id"), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    occurred_at = db.Column(db.DateTime(timezone=True), default=func.now(), nullable=False)
    note_content = db.Column(db.Text, nullable=True)
    # Free text kept alongside the countable outcomes. Was "outcome" before SOTS-19.
    outcome_notes = db.Column(db.String(200), nullable=True)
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
    outcomes = db.relationship(
        "InteractionOutcome",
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


class InteractionOutcome(db.Model):
    """One ticked outcome on an interaction. Several can belong to one interaction."""

    __tablename__ = "interaction_outcomes"
    __table_args__ = (
        db.UniqueConstraint("interaction_id", "outcome_type", name="uq_interaction_outcome"),
    )

    id = db.Column(db.Integer, primary_key=True)
    interaction_id = db.Column(
        db.Integer, db.ForeignKey("case_interactions.id"), nullable=False, index=True
    )
    # A code from InteractionOutcomeType.CHOICES. Reports count by this.
    outcome_type = db.Column(db.String(50), nullable=False, index=True)
    # The label at the time of saving, so old rows keep their wording.
    label = db.Column(db.String(200), nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), default=func.now())
