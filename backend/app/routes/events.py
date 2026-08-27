"""
Event CRUD + listing/filtering endpoints. Any authenticated
user can create an event (acting as its organizer); only the
organizer or an admin can edit/delete it.
"""
from datetime import datetime
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt

from app.extensions import db
from app.models import Event
from app.utils.validators import require_fields

events_bp = Blueprint("events", __name__, url_prefix="/api/events")


def _parse_datetime(value: str):
    return datetime.fromisoformat(value)


@events_bp.get("")
def list_events():
    """Public listing with optional filters: category, status, search."""
    query = Event.query

    category = request.args.get("category")
    status = request.args.get("status")
    search = request.args.get("search")

    if category:
        query = query.filter(Event.category == category)
    if status:
        query = query.filter(Event.status == status)
    else:
        query = query.filter(Event.status != "draft")
    if search:
        like = f"%{search}%"
        query = query.filter(Event.title.ilike(like))

    events = query.order_by(Event.start_datetime.asc()).all()
    return jsonify([e.to_dict() for e in events]), 200


@events_bp.get("/<int:event_id>")
def get_event(event_id):
    event = Event.query.get_or_404(event_id)
    return jsonify(event.to_dict()), 200


@events_bp.post("")
@jwt_required()
def create_event():
    data = request.get_json(silent=True) or {}
    required = ["title", "location", "start_datetime", "end_datetime", "capacity"]
    missing = require_fields(data, required)
    if missing:
        return jsonify({"error": f"Missing fields: {', '.join(missing)}"}), 400

    try:
        start_dt = _parse_datetime(data["start_datetime"])
        end_dt = _parse_datetime(data["end_datetime"])
    except ValueError:
        return jsonify({"error": "Dates must be ISO 8601 strings"}), 400

    if end_dt <= start_dt:
        return jsonify({"error": "end_datetime must be after start_datetime"}), 400

    try:
        capacity = int(data["capacity"])
        if capacity <= 0:
            raise ValueError
    except (ValueError, TypeError):
        return jsonify({"error": "capacity must be a positive integer"}), 400

    event = Event(
        title=data["title"].strip(),
        description=data.get("description", "").strip(),
        category=data.get("category", "General").strip() or "General",
        location=data["location"].strip(),
        start_datetime=start_dt,
        end_datetime=end_dt,
        capacity=capacity,
        status=data.get("status", "published"),
        organizer_id=int(get_jwt_identity()),
    )
    db.session.add(event)
    db.session.commit()
    return jsonify(event.to_dict()), 201


@events_bp.put("/<int:event_id>")
@jwt_required()
def update_event(event_id):
    event = Event.query.get_or_404(event_id)
    claims = get_jwt()
    current_user_id = int(get_jwt_identity())

    if event.organizer_id != current_user_id and claims.get("role") != "admin":
        return jsonify({"error": "Not authorized to edit this event"}), 403

    data = request.get_json(silent=True) or {}
    for field in ["title", "description", "category", "location", "status"]:
        if field in data:
            setattr(event, field, data[field])
    if "start_datetime" in data:
        event.start_datetime = _parse_datetime(data["start_datetime"])
    if "end_datetime" in data:
        event.end_datetime = _parse_datetime(data["end_datetime"])
    if "capacity" in data:
        event.capacity = int(data["capacity"])

    db.session.commit()
    return jsonify(event.to_dict()), 200


@events_bp.delete("/<int:event_id>")
@jwt_required()
def delete_event(event_id):
    event = Event.query.get_or_404(event_id)
    claims = get_jwt()
    current_user_id = int(get_jwt_identity())

    if event.organizer_id != current_user_id and claims.get("role") != "admin":
        return jsonify({"error": "Not authorized to delete this event"}), 403

    db.session.delete(event)
    db.session.commit()
    return jsonify({"message": "Event deleted"}), 200


@events_bp.get("/mine")
@jwt_required()
def my_events():
    current_user_id = int(get_jwt_identity())
    events = Event.query.filter_by(organizer_id=current_user_id).order_by(Event.start_datetime.desc()).all()
    return jsonify([e.to_dict() for e in events]), 200
