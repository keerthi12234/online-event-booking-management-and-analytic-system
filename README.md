# EventHub — Online Event Management and Analytics System

A full-stack event management platform: users register, browse, and
sign up for events; organizers create and manage events; admins get
an analytics dashboard backed by Power BI.

**Stack:** React (Vite) frontend · Flask REST API backend · MySQL
database · JWT authentication · Power BI (DAX) analytics.

## Project structure

```
event-management-system/
├── backend/                  Flask API (clean, layered architecture)
│   ├── app/
│   │   ├── models/           SQLAlchemy models: User, Event, Registration
│   │   ├── routes/           Blueprints: auth, events, registrations, admin, analytics
│   │   ├── utils/            Decorators (admin_required) & validators
│   │   ├── config.py         Env-based configuration
│   │   └── extensions.py     db, jwt, bcrypt, cors instances
│   ├── run.py                Dev entrypoint
│   ├── seed_data.py          Sample data generator (users/events/registrations)
│   ├── schema.sql            Reference schema for MySQL / Power BI
│   ├── requirements.txt
│   └── .env.example
├── frontend/                 React SPA
│   ├── src/
│   │   ├── api/api.js        Axios instance w/ JWT interceptor
│   │   ├── context/AuthContext.jsx
│   │   ├── components/       Reusable: Navbar, EventCard, StatCard, RegistrationTable, ProtectedRoute, Loader
│   │   ├── pages/             Events, EventDetail, CreateEvent, MyRegistrations, Login, Register, AdminDashboard
│   │   └── styles/index.css
│   ├── package.json
│   └── .env.example
├── powerbi/
│   ├── connection_guide.md   How to connect Power BI to MySQL (or CSV)
│   └── dax_measures.md       Ready-to-use DAX measures for the dashboard
└── README.md
```

## 1. Backend setup

```bash
cd backend
python -m venv venv
source venv/bin/activate        # venv\Scripts\activate on Windows
pip install -r requirements.txt

cp .env.example .env            # then edit DB_USER / DB_PASSWORD etc.
```

Create the database in MySQL (run once):

```sql
CREATE DATABASE event_management_db CHARACTER SET utf8mb4;
```

Start the API (creates tables automatically on first run):

```bash
python run.py
```

Load sample data (30 users, 15 events, ~250 registrations):

```bash
python seed_data.py
```

Admin login created by the seed script: **admin@eventhub.com / Admin@123**

API runs at `http://localhost:5000`, health check at `/api/health`.

## 2. Frontend setup

```bash
cd frontend
npm install
cp .env.example .env             # VITE_API_URL=http://localhost:5000/api
npm run dev
```

App runs at `http://localhost:5173`.

## 3. API overview

| Method | Endpoint                                  | Auth        | Purpose                        |
|--------|--------------------------------------------|-------------|---------------------------------|
| POST   | `/api/auth/register`                       | —           | Create account                  |
| POST   | `/api/auth/login`                          | —           | Get JWT                         |
| GET    | `/api/auth/me`                             | user        | Current user profile            |
| GET    | `/api/events`                              | —           | List/filter/search events       |
| POST   | `/api/events`                              | user        | Create event                    |
| PUT    | `/api/events/<id>`                         | owner/admin | Edit event                      |
| DELETE | `/api/events/<id>`                         | owner/admin | Delete event                    |
| POST   | `/api/registrations/<event_id>`            | user        | Register (auto-waitlist if full)|
| DELETE | `/api/registrations/<event_id>`            | user        | Cancel own registration         |
| GET    | `/api/registrations/mine`                  | user        | My registrations                |
| GET    | `/api/registrations/event/<id>`            | owner/admin | Event roster                    |
| GET    | `/api/analytics/summary`                   | admin       | Dashboard KPIs & chart data      |
| GET    | `/api/analytics/export/{users,events,registrations}` | admin | CSV export for Power BI |
| GET    | `/api/admin/users`                         | admin       | List all users                  |

## 4. Power BI analytics

See `powerbi/connection_guide.md` to connect Power BI Desktop directly
to MySQL (or import the CSV exports from the admin dashboard), and
`powerbi/dax_measures.md` for ready-to-paste DAX measures (fill rate,
cancellation rate, registration trends, top events, etc.). The
in-app Admin Dashboard also shows the same KPIs with live charts so
the analytics are visible without opening Power BI.

## 5. Sample / demo accounts (after running seed_data.py)

- Admin: `admin@eventhub.com` / `Admin@123`
- Any seeded user: `<name>.<lastname><n>@example.com` / `Password@123`
  (see the `users` table or the CSV export for exact emails)

## 6. Architecture notes

- **Clean separation:** frontend and backend are independent apps
  communicating only over the REST API — no shared code, no server-
  rendered templates.
- **Backend layering:** `routes/` (HTTP concerns) → `models/` (data +
  business rules like `seats_remaining`) → `extensions.py` (shared
  infra). `utils/` holds cross-cutting helpers (auth decorator,
  validators) instead of duplicating checks in every route.
- **Frontend layering:** `pages/` (routed screens) compose
  `components/` (presentational, reusable) and call the API only
  through `api/api.js` and `context/AuthContext.jsx`, so no component
  touches `localStorage` or headers directly.
- **Auth:** stateless JWT with a `role` claim; `admin_required` and
  `ProtectedRoute` enforce it on backend and frontend respectively.
