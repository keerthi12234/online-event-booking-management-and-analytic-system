# DAX Measures for the Event Analytics Dashboard

Create a dedicated measures table in Power BI (Modeling → New Table →
name it `_Measures`, one blank column) and add these there, or add
them directly on the `registrations` / `events` tables.

## Core counts

```dax
Total Registrations = COUNTROWS(registrations)

Total Events = DISTINCTCOUNT(events[id])

Total Users = DISTINCTCOUNT(users[id])

Confirmed Registrations =
CALCULATE(
    [Total Registrations],
    registrations[status] = "confirmed"
)

Cancelled Registrations =
CALCULATE(
    [Total Registrations],
    registrations[status] = "cancelled"
)

Waitlisted Registrations =
CALCULATE(
    [Total Registrations],
    registrations[status] = "waitlisted"
)
```

## Rates

```dax
Cancellation Rate % =
DIVIDE([Cancelled Registrations], [Total Registrations], 0) * 100

Attendance Rate % =
DIVIDE(
    CALCULATE([Total Registrations], registrations[status] = "attended"),
    [Confirmed Registrations] + CALCULATE([Total Registrations], registrations[status] = "attended"),
    0
) * 100

Fill Rate % =
DIVIDE(
    [Confirmed Registrations],
    SUM(events[capacity]),
    0
) * 100
```

## Capacity & seats

```dax
Total Capacity = SUM(events[capacity])

Seats Remaining =
[Total Capacity] - [Confirmed Registrations]

Average Event Capacity = AVERAGE(events[capacity])
```

## Time intelligence

Requires a Date table (Modeling → New Table → CALENDAR / CALENDARAUTO
based on `registrations[registered_at]` and `events[start_datetime]`,
then mark it as a Date table).

```dax
Registrations MTD =
TOTALMTD([Total Registrations], 'Date'[Date])

Registrations Last 30 Days =
CALCULATE(
    [Total Registrations],
    DATESINPERIOD('Date'[Date], MAX('Date'[Date]), -30, DAY)
)

Registrations Growth % =
VAR CurrentPeriod = [Total Registrations]
VAR PreviousPeriod =
    CALCULATE([Total Registrations], DATEADD('Date'[Date], -1, MONTH))
RETURN
    DIVIDE(CurrentPeriod - PreviousPeriod, PreviousPeriod, 0) * 100
```

## Ranking / top-N

```dax
Event Registration Rank =
RANKX(
    ALL(events[title]),
    CALCULATE([Total Registrations]),
    ,
    DESC
)

Top Category by Registrations =
CALCULATE(
    SELECTEDVALUE(events[category]),
    TOPN(1, VALUES(events[category]), CALCULATE([Total Registrations]), DESC)
)
```

## Suggested visuals

| Visual              | Fields                                          |
|---------------------|--------------------------------------------------|
| KPI cards           | `[Total Users]`, `[Total Events]`, `[Total Registrations]`, `[Fill Rate %]` |
| Pie / donut chart    | `events[category]` vs `[Total Events]`           |
| Stacked bar chart    | `registrations[status]` vs `[Total Registrations]` by `events[category]` |
| Line chart           | `Date[Date]` vs `[Registrations MTD]`            |
| Table with rank      | `events[title]`, `[Total Registrations]`, `[Event Registration Rank]` |
| Gauge                | `[Fill Rate %]` against a 100% target             |
