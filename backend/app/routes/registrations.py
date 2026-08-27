"""
Registration management: a user registers/unregisters for an
event; organizers/admins can view and update the roster.
Handles the capacity check and waitlisting in one place.
"""
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt

from app.extensions import db
from app.models import Event, Registration

registrations_bp = Blueprint("registrations", __name__, url_prefix="/api/registrations")


@registrations_bp.post("/<int:event_id>")
@jwt_required()
def register_for_event(event_id):
    user_id = int(get_jwt_identity())
    event = Event.query.get_or_404(event_id)

    existing = Registration.query.filter_by(event_id=event_id, user_id=user_id).first()
    if existing and existing.status != "cancelled":
        return jsonify({"error": "Already registered for this event"}), 409

    status = "confirmed" if event.seats_remaining > 0 else "waitlisted"

    if existing:
        existing.status = status
        registration = existing
    else:
        registration = Registration(event_id=event_id, user_id=user_id, status=status)
        db.session.add(registration)

    db.session.commit()
    return jsonify(registration.to_dict()), 201


@registrations_bp.delete("/<int:event_id>")
@jwt_required()
def cancel_registration(event_id):
    user_id = int(get_jwt_identity())
    registration = Registration.query.filter_by(event_id=event_id, user_id=user_id).first_or_404()
    registration.status = "cancelled"
    db.session.commit()
    return jsonify({"message": "Registration cancelled"}), 200


@registrations_bp.get("/mine")
@jwt_required()
def my_registrations():
    user_id = int(get_jwt_identity())
    regs = Registration.query.filter_by(user_id=user_id).order_by(Registration.registered_at.desc()).all()
    return jsonify([r.to_dict() for r in regs]), 200


@registrations_bp.get("/event/<int:event_id>")
@jwt_required()
def event_roster(event_id):
    """Organizer of the event, or an admin, can view its roster."""
    event = Event.query.get_or_404(event_id)
    claims = get_jwt()
    current_user_id = int(get_jwt_identity())

    if event.organizer_id != current_user_id and claims.get("role") != "admin":
        return jsonify({"error": "Not authorized to view this roster"}), 403

    regs = Registration.query.filter_by(event_id=event_id).order_by(Registration.registered_at.asc()).all()
    return jsonify([r.to_dict() for r in regs]), 200


@registrations_bp.put("/<int:registration_id>/status")
@jwt_required()
def update_registration_status(registration_id):
    registration = Registration.query.get_or_404(registration_id)
    claims = get_jwt()
    current_user_id = int(get_jwt_identity())

    if registration.event.organizer_id != current_user_id and claims.get("role") != "admin":
        return jsonify({"error": "Not authorized"}), 403

    data = request.get_json(silent=True) or {}
    new_status = data.get("status")
    if new_status not in {"confirmed", "waitlisted", "cancelled", "attended"}:
        return jsonify({"error": "Invalid status"}), 400

    registration.status = new_status
    db.session.commit()
    return jsonify(registration.to_dict()), 200
