"""
Admin-only user management endpoints, separate from analytics
so permissions/routing concerns stay grouped by resource.
"""
from flask import Blueprint, jsonify, request

from app.extensions import db
from app.models import User
from app.utils.decorators import admin_required

admin_bp = Blueprint("admin", __name__, url_prefix="/api/admin")


@admin_bp.get("/users")
@admin_required
def list_users():
    users = User.query.order_by(User.created_at.desc()).all()
    return jsonify([u.to_dict() for u in users]), 200


@admin_bp.put("/users/<int:user_id>/role")
@admin_required
def update_role(user_id):
    user = User.query.get_or_404(user_id)
    data = request.get_json(silent=True) or {}
    role = data.get("role")
    if role not in {"user", "admin"}:
        return jsonify({"error": "Invalid role"}), 400
    user.role = role
    db.session.commit()
    return jsonify(user.to_dict()), 200
