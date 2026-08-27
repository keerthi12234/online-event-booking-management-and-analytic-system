-- Run this once against MySQL to create the database before starting
-- the Flask app (which will create the tables via SQLAlchemy on
-- first run). This file is also handy as a reference schema for
-- Power BI when writing native SQL queries.

CREATE DATABASE IF NOT EXISTS event_management_db
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE event_management_db;

-- Tables below are created automatically by `python run.py`
-- (SQLAlchemy db.create_all()). They are listed here only for
-- documentation / Power BI reference:
--
-- users(id, full_name, email, password_hash, role, created_at)
-- events(id, title, description, category, location, start_datetime,
--        end_datetime, capacity, status, organizer_id, created_at)
-- registrations(id, event_id, user_id, status, registered_at)
