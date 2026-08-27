"""
Populates the database with realistic sample data: users, events,
and registrations, so the frontend and the Power BI dashboard have
something meaningful to show immediately.

Usage:
    python seed_data.py            # adds sample data (skips if users exist)
    python seed_data.py --reset    # drops and recreates all tables first
"""
import random
import sys
from datetime import datetime, timedelta, timezone

from app import create_app
from app.extensions import db
from app.models import User, Event, Registration

CATEGORIES = ["Technology", "Business", "Music", "Sports", "Education", "Health"]
CITIES = ["Bengaluru", "Mysuru", "Mandya", "Hyderabad", "Pune", "Chennai", "Delhi"]

FIRST_NAMES = ["Aarav", "Vihaan", "Ananya", "Diya", "Kabir", "Meera", "Rohan",
               "Sanya", "Ishaan", "Priya", "Arjun", "Neha", "Karan", "Riya",
               "Aditya", "Pooja", "Vikram", "Sneha", "Rahul", "Divya"]
LAST_NAMES = ["Sharma", "Reddy", "Gowda", "Iyer", "Nair", "Rao", "Kumar",
              "Patil", "Naidu", "Mehta"]

EVENT_TITLES = [
    ("AI & Machine Learning Summit", "Technology"),
    ("Cloud Computing Bootcamp", "Technology"),
    ("Startup Founders Meetup", "Business"),
    ("Digital Marketing Workshop", "Business"),
    ("Indie Music Night", "Music"),
    ("Classical Fusion Concert", "Music"),
    ("Inter-College Cricket Cup", "Sports"),
    ("City Marathon", "Sports"),
    ("Career Guidance Seminar", "Education"),
    ("Research Paper Writing Workshop", "Education"),
    ("Mental Wellness Camp", "Health"),
    ("Yoga & Nutrition Fest", "Health"),
    ("Full Stack Developer Meetup", "Technology"),
    ("Product Management 101", "Business"),
    ("Battle of the Bands", "Music"),
]


def random_name():
    return f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}"


def seed(reset=False):
    app = create_app()
    with app.app_context():
        if reset:
            db.drop_all()
        db.create_all()

        if not reset and User.query.count() > 0:
            print("Database already has data. Use --reset to start fresh.")
            return

        # --- Admin ---
        admin = User(full_name="System Admin", email="admin@eventhub.com", role="admin")
        admin.set_password("Admin@123")
        db.session.add(admin)

        # --- Regular users (organizers + attendees) ---
        users = []
        used_emails = set()
        for i in range(30):
            name = random_name()
            email = f"{name.lower().replace(' ', '.')}{i}@example.com"
            used_emails.add(email)
            user = User(full_name=name, email=email, role="user")
            user.set_password("Password@123")
            users.append(user)
        db.session.add_all(users)
        db.session.commit()

        all_users = [admin] + users

        # --- Events ---
        events = []
        now = datetime.now(timezone.utc)
        for title, category in EVENT_TITLES:
            organizer = random.choice(users)
            start = now + timedelta(days=random.randint(-20, 40), hours=random.randint(9, 17))
            end = start + timedelta(hours=random.choice([2, 3, 4]))
            status = "completed" if start < now else "published"
            event = Event(
                title=title,
                description=f"{title} is a community event focused on {category.lower()} "
                            f"topics, open to students and professionals alike.",
                category=category,
                location=f"{random.choice(CITIES)} Convention Center",
                start_datetime=start,
                end_datetime=end,
                capacity=random.choice([30, 50, 80, 120, 200]),
                status=status,
                organizer_id=organizer.id,
            )
            events.append(event)
        db.session.add_all(events)
        db.session.commit()

        # --- Registrations ---
        registrations = []
        for event in events:
            attendees = random.sample(all_users, k=min(len(all_users), random.randint(5, 25)))
            for attendee in attendees:
                if attendee.id == event.organizer_id:
                    continue
                taken = sum(1 for r in registrations if r.event_id == event.id and r.status != "cancelled")
                if taken >= event.capacity:
                    status = "waitlisted"
                else:
                    status = random.choices(
                        ["confirmed", "attended", "cancelled"],
                        weights=[0.6, 0.3, 0.1],
                    )[0]
                registrations.append(
                    Registration(event_id=event.id, user_id=attendee.id, status=status)
                )
        db.session.add_all(registrations)
        db.session.commit()

        print(f"Seeded {len(all_users)} users, {len(events)} events, "
              f"{len(registrations)} registrations.")
        print("Admin login -> email: admin@eventhub.com  password: Admin@123")


if __name__ == "__main__":
    seed(reset="--reset" in sys.argv)
