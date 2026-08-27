"""
Application factory. Keeping this thin (config -> extensions ->
routes -> error handlers) is what makes the rest of the codebase
testable and keeps import order simple.
"""
import os
from flask import Flask, jsonify

from app.config import config_by_name
from app.extensions import db, migrate, jwt, bcrypt, cors
from app.routes import register_routes


def create_app(env=None):
    app = Flask(__name__)
    env = env or os.getenv("FLASK_ENV", "development")
    app.config.from_object(config_by_name.get(env, config_by_name["development"]))

    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    bcrypt.init_app(app)
    cors.init_app(app, resources={r"/api/*": {"origins": app.config["FRONTEND_ORIGIN"]}})

    register_routes(app)

    @app.get("/api/health")
    def health():
        return jsonify({"status": "ok"}), 200

    @app.errorhandler(404)
    def not_found(err):
        return jsonify({"error": "Resource not found"}), 404

    @app.errorhandler(500)
    def server_error(err):
        return jsonify({"error": "Internal server error"}), 500

    return app
