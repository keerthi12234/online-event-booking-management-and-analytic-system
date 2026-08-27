"""
Import all models here so that Flask-Migrate / db.create_all()
discover them via a single `from app.models import *`.
"""
from app.models.user import User
from app.models.event import Event
from app.models.registration import Registration

__all__ = ["User", "Event", "Registration"]
