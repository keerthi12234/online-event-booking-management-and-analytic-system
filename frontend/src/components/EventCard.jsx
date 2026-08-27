import { Link } from "react-router-dom";

/**
 * Reusable summary card used on the Events list page. Accepts a
 * plain event object so it can also be reused for "my events" or
 * search results without any extra adapter.
 */
export default function EventCard({ event }) {
  const start = new Date(event.start_datetime);

  return (
    <div className="card event-card">
      <div className="event-card-header">
        <span className="badge">{event.category}</span>
        <span className={`badge status-${event.status}`}>{event.status}</span>
      </div>
      <h3>{event.title}</h3>
      <p className="muted">{event.location}</p>
      <p className="muted">
        {start.toLocaleDateString()} · {start.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })}
      </p>
      <p className="seats">
        {event.seats_remaining} / {event.capacity} seats left
      </p>
      <Link to={`/events/${event.id}`} className="btn btn-primary btn-block">
        View details
      </Link>
    </div>
  );
}
