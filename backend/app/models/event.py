from datetime import datetime, timezone
from app.extensions import db


class Event(db.Model):
    """
    An event created by an organizer (any authenticated user).
    capacity is used to compute remaining seats and to flag
    events as full for the registration flow.
    """
    __tablename__ = "events"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(180), nullable=False)
    description = db.Column(db.Text, nullable=True)
    category = db.Column(db.String(80), nullable=False, default="General")
    location = db.Column(db.String(180), nullable=False)
    start_datetime = db.Column(db.DateTime, nullable=False)
    end_datetime = db.Column(db.DateTime, nullable=False)
    capacity = db.Column(db.Integer, nullable=False, default=100)
    status = db.Column(
        db.Enum("draft", "published", "cancelled", "completed", name="event_status"),
        default="published",
        nullable=False,
    )
    organizer_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    organizer = db.relationship("User", back_populates="events")
    registrations = db.relationship("Registration", back_populates="event", cascade="all, delete-orphan")

    @property
    def seats_taken(self) -> int:
        return sum(1 for r in self.registrations if r.status != "cancelled")

    @property
    def seats_remaining(self) -> int:
        return max(self.capacity - self.seats_taken, 0)

    def to_dict(self, include_organizer=True):
        data = {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "category": self.category,
            "location": self.location,
            "start_datetime": self.start_datetime.isoformat() if self.start_datetime else None,
            "end_datetime": self.end_datetime.isoformat() if self.end_datetime else None,
            "capacity": self.capacity,
            "status": self.status,
            "seats_taken": self.seats_taken,
            "seats_remaining": self.seats_remaining,
            "organizer_id": self.organizer_id,
        }
        if include_organizer and self.organizer:
            data["organizer_name"] = self.organizer.full_name
        return data
