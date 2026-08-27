"""
Analytics endpoints for the admin dashboard and for Power BI.

Two ways to feed Power BI, both supported:
1. Connect Power BI directly to MySQL (recommended - see
   /powerbi/connection_guide.md) and build DAX measures over
   the raw tables/views.
2. Use the CSV export endpoints below with Power BI's Web
   connector, or download them and use "Import from file".

The JSON summary endpoints here also power the in-app admin
dashboard charts (rendered with a lightweight chart library on
the frontend) so the same numbers are visible without opening
Power BI.
"""
import csv
import io
from datetime import datetime, timedelta, timezone

from flask import Blueprint, jsonify, Response
from sqlalchemy import func

from app.extensions import db
from app.models import User, Event, Registration
from app.utils.decorators import admin_required

analytics_bp = Blueprint("analytics", __name__, url_prefix="/api/analytics")


@analytics_bp.get("/summary")
@admin_required
def summary():
    total_users = User.query.count()
    total_events = Event.query.count()
    total_registrations = Registration.query.count()
    active_events = Event.query.filter(Event.status == "published").count()

    by_status = dict(
        db.session.query(Registration.status, func.count(Registration.id))
        .group_by(Registration.status)
        .all()
    )

    by_category = dict(
        db.session.query(Event.category, func.count(Event.id))
        .group_by(Event.category)
        .all()
    )

    top_events_rows = (
        db.session.query(Event.title, func.count(Registration.id).label("regs"))
        .join(Registration, Registration.event_id == Event.id)
        .group_by(Event.id)
        .order_by(func.count(Registration.id).desc())
        .limit(5)
        .all()
    )
    top_events = [{"title": t, "registrations": r} for t, r in top_events_rows]

    since = datetime.now(timezone.utc) - timedelta(days=30)
    trend_rows = (
        db.session.query(func.date(Registration.registered_at), func.count(Registration.id))
        .filter(Registration.registered_at >= since)
        .group_by(func.date(Registration.registered_at))
        .order_by(func.date(Registration.registered_at))
        .all()
    )
    registration_trend = [{"date": str(d), "count": c} for d, c in trend_rows]

    return jsonify({
        "total_users": total_users,
        "total_events": total_events,
        "total_registrations": total_registrations,
        "active_events": active_events,
        "registrations_by_status": by_status,
        "events_by_category": by_category,
        "top_events": top_events,
        "registration_trend_30d": registration_trend,
    }), 200


def _csv_response(rows, header, filename):
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(header)
    writer.writerows(rows)
    return Response(
        buffer.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )


@analytics_bp.get("/export/users")
@admin_required
def export_users():
    users = User.query.all()
    rows = [(u.id, u.full_name, u.email, u.role, u.created_at) for u in users]
    return _csv_response(rows, ["id", "full_name", "email", "role", "created_at"], "users_export.csv")


@analytics_bp.get("/export/events")
@admin_required
def export_events():
    events = Event.query.all()
    rows = [
        (e.id, e.title, e.category, e.location, e.start_datetime, e.end_datetime,
         e.capacity, e.seats_taken, e.status, e.organizer_id)
        for e in events
    ]
    header = ["id", "title", "category", "location", "start_datetime", "end_datetime",
              "capacity", "seats_taken", "status", "organizer_id"]
    return _csv_response(rows, header, "events_export.csv")


@analytics_bp.get("/export/registrations")
@admin_required
def export_registrations():
    regs = Registration.query.all()
    rows = [
        (r.id, r.event_id, r.event.title if r.event else "", r.user_id,
         r.attendee.full_name if r.attendee else "", r.status, r.registered_at)
        for r in regs
    ]
    header = ["id", "event_id", "event_title", "user_id", "attendee_name", "status", "registered_at"]
    return _csv_response(rows, header, "registrations_export.csv")
