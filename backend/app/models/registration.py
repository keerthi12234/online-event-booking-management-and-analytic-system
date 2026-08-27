from datetime import datetime, timezone
from app.extensions import db


class Registration(db.Model):
    """
    Links a user to an event they've signed up for. A unique
    constraint prevents duplicate sign-ups for the same event.
    """
    __tablename__ = "registrations"
    __table_args__ = (
        db.UniqueConstraint("event_id", "user_id", name="uq_event_user"),
    )

    id = db.Column(db.Integer, primary_key=True)
    event_id = db.Column(db.Integer, db.ForeignKey("events.id"), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    status = db.Column(
        db.Enum("confirmed", "waitlisted", "cancelled", "attended", name="registration_status"),
        default="confirmed",
        nullable=False,
    )
    registered_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    event = db.relationship("Event", back_populates="registrations")
    attendee = db.relationship("User", back_populates="registrations")

    def to_dict(self):
        return {
            "id": self.id,
            "event_id": self.event_id,
            "event_title": self.event.title if self.event else None,
            "user_id": self.user_id,
            "attendee_name": self.attendee.full_name if self.attendee else None,
            "attendee_email": self.attendee.email if self.attendee else None,
            "status": self.status,
            "registered_at": self.registered_at.isoformat() if self.registered_at else None,
        }
