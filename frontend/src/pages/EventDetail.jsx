import { useEffect, useState } from "react";
import { useParams, useNavigate } from "react-router-dom";
import api from "../api/api";
import Loader from "../components/Loader";
import RegistrationTable from "../components/RegistrationTable";
import { useAuth } from "../context/AuthContext";

export default function EventDetail() {
  const { id } = useParams();
  const navigate = useNavigate();
  const { user, isAdmin } = useAuth();
  const [event, setEvent] = useState(null);
  const [roster, setRoster] = useState(null);
  const [loading, setLoading] = useState(true);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  const loadEvent = () => {
    api.get(`/events/${id}`).then((res) => setEvent(res.data));
  };

  useEffect(() => {
    setLoading(true);
    api
      .get(`/events/${id}`)
      .then((res) => setEvent(res.data))
      .catch(() => setError("Event not found"))
      .finally(() => setLoading(false));
  }, [id]);

  useEffect(() => {
    if (!event || !user) return;
    const canSeeRoster = isAdmin || event.organizer_id === user.id;
    if (canSeeRoster) {
      api.get(`/registrations/event/${id}`).then((res) => setRoster(res.data));
    }
  }, [event, user, isAdmin, id]);

  const handleRegister = async () => {
    setMessage("");
    setError("");
    try {
      const res = await api.post(`/registrations/${id}`);
      setMessage(
        res.data.status === "waitlisted"
          ? "Event is full — you've been added to the waitlist."
          : "You're registered!"
      );
      loadEvent();
    } catch (err) {
      setError(err.response?.data?.error || "Could not register");
    }
  };

  const handleDelete = async () => {
    if (!window.confirm("Delete this event?")) return;
    await api.delete(`/events/${id}`);
    navigate("/");
  };

  if (loading) return <Loader />;
  if (!event) return <p className="error-text">{error || "Event not found"}</p>;

  const canManage = user && (isAdmin || event.organizer_id === user.id);

  return (
    <div className="page">
      <div className="card event-detail">
        <span className="badge">{event.category}</span>
        <h1>{event.title}</h1>
        <p className="muted">{event.location}</p>
        <p className="muted">
          {new Date(event.start_datetime).toLocaleString()} — {new Date(event.end_datetime).toLocaleString()}
        </p>
        <p>{event.description}</p>
        <p className="seats">{event.seats_remaining} / {event.capacity} seats left</p>

        {message && <p className="success-text">{message}</p>}
        {error && <p className="error-text">{error}</p>}

        {user && !canManage && (
          <button className="btn btn-primary" onClick={handleRegister}>
            Register for this event
          </button>
        )}
        {!user && <p className="muted">Log in to register for this event.</p>}

        {canManage && (
          <div className="button-row">
            <button className="btn btn-ghost" onClick={handleDelete}>Delete event</button>
          </div>
        )}
      </div>

      {canManage && roster && (
        <div className="card">
          <h2>Roster ({roster.length})</h2>
          <RegistrationTable registrations={roster} />
        </div>
      )}
    </div>
  );
}
