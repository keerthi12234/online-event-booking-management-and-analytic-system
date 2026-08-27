import { useEffect, useState } from "react";
import api from "../api/api";
import EventCard from "../components/EventCard";
import Loader from "../components/Loader";

const CATEGORIES = ["All", "Technology", "Business", "Music", "Sports", "Education", "Health"];

export default function Events() {
  const [events, setEvents] = useState([]);
  const [loading, setLoading] = useState(true);
  const [category, setCategory] = useState("All");
  const [search, setSearch] = useState("");
  const [error, setError] = useState("");

  useEffect(() => {
    const params = {};
    if (category !== "All") params.category = category;
    if (search) params.search = search;

    setLoading(true);
    api
      .get("/events", { params })
      .then((res) => setEvents(res.data))
      .catch(() => setError("Could not load events"))
      .finally(() => setLoading(false));
  }, [category, search]);

  return (
    <div className="page">
      <div className="page-header">
        <h1>Upcoming Events</h1>
        <input
          className="search-input"
          placeholder="Search events..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
        />
      </div>

      <div className="chip-row">
        {CATEGORIES.map((c) => (
          <button
            key={c}
            className={`chip ${category === c ? "chip-active" : ""}`}
            onClick={() => setCategory(c)}
          >
            {c}
          </button>
        ))}
      </div>

      {loading && <Loader label="Loading events..." />}
      {error && <p className="error-text">{error}</p>}
      {!loading && !events.length && <p className="muted">No events found.</p>}

      <div className="grid">
        {events.map((event) => (
          <EventCard key={event.id} event={event} />
        ))}
      </div>
    </div>
  );
}
