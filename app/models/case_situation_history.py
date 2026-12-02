from sqlalchemy.sql import func

from app.extensions import db


class CaseSituationHistory(db.Model):
    __tablename__ = "case_situation_history"

    id = db.Column(db.Integer, primary_key=True)
    case_id = db.Column(db.Integer, db.ForeignKey("cases.id"), nullable=False, index=True)
    # A cleared situation is recorded as NULL.
    new_situation = db.Column(db.String(100), nullable=True)
    # Legacy snapshots have no known author for the recorded situation.
    changed_by_user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    changed_at = db.Column(db.DateTime(timezone=True), nullable=False, default=func.now())
