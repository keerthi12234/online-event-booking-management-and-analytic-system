"""
Registers every blueprint on the Flask app. app/__init__.py
calls register_routes(app) once, at startup.
"""
from app.routes.auth import auth_bp
from app.routes.events import events_bp
from app.routes.registrations import registrations_bp
from app.routes.admin import admin_bp
from app.routes.analytics import analytics_bp


def register_routes(app):
    app.register_blueprint(auth_bp)
    app.register_blueprint(events_bp)
    app.register_blueprint(registrations_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(analytics_bp)
