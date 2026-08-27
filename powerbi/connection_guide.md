# Connecting Power BI to the Event Management Database

Power BI Desktop can read the MySQL database directly, which is the
recommended approach because the report refreshes live as the app's
data changes.

## 1. Install the MySQL connector

Power BI needs the MySQL Connector/NET driver installed on the same
machine as Power BI Desktop. Download it from the official MySQL
site ("Connector/NET") and install it, then restart Power BI Desktop.

## 2. Connect

1. Power BI Desktop → **Get Data** → **More...** → search **MySQL database**.
2. Server: `localhost:3306` (or your DB host/port).
3. Database: `event_management_db`.
4. Choose **DirectQuery** for a live-refreshing dashboard, or
   **Import** for a snapshot you refresh manually/on a schedule.
5. Enter the MySQL username/password from your `backend/.env` file.
6. Select the tables: `users`, `events`, `registrations`. Click **Load**.

## 3. Build relationships

Power BI should auto-detect these, but verify in **Model view**:

- `events.organizer_id` → `users.id` (many-to-one)
- `registrations.event_id` → `events.id` (many-to-one)
- `registrations.user_id` → `users.id` (many-to-one)

## 4. Alternative: CSV import (no DB access needed)

If Power BI can't reach the MySQL server directly (e.g. it's on a
different network), use the admin dashboard's **Export CSV** buttons
(Users / Events / Registrations), or call these endpoints directly
with an admin JWT:

```
GET /api/analytics/export/users
GET /api/analytics/export/events
GET /api/analytics/export/registrations
```

In Power BI: **Get Data → Text/CSV**, pick each downloaded file, and
build the same relationships described above manually in Model view.

## 5. Add the DAX measures

Once the tables are loaded, open `dax_measures.md` in this folder and
paste each measure into a new measure on the appropriate table
(usually `registrations` or a dedicated `_Measures` table).
