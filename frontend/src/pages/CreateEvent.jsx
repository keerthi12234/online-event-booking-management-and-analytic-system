import { useState } from "react";
import { useNavigate } from "react-router-dom";
import api from "../api/api";

export default function CreateEvent() {
  const navigate = useNavigate();
  const [form, setForm] = useState({
    title: "",
    description: "",
    category: "Technology",
    location: "",
    start_datetime: "",
    end_datetime: "",
    capacity: 50,
  });
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const update = (field) => (e) =>
    setForm((f) => ({ ...f, [field]: e.target.value }));

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      const res = await api.post("/events", form);
      navigate(`/events/${res.data.id}`);
    } catch (err) {
      setError(err.response?.data?.error || "Could not create event");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="page">
      <form className="card auth-form" onSubmit={handleSubmit}>
        <h2>Create an event</h2>
        {error && <p className="error-text">{error}</p>}

        <label>Title</label>
        <input value={form.title} onChange={update("title")} required />

        <label>Description</label>
        <textarea rows={4} value={form.description} onChange={update("description")} />

        <label>Category</label>
        <select value={form.category} onChange={update("category")}>
          {["Technology", "Business", "Music", "Sports", "Education", "Health"].map((c) => (
            <option key={c} value={c}>{c}</option>
          ))}
        </select>

        <label>Location</label>
        <input value={form.location} onChange={update("location")} required />

        <label>Start date & time</label>
        <input type="datetime-local" value={form.start_datetime} onChange={update("start_datetime")} required />

        <label>End date & time</label>
        <input type="datetime-local" value={form.end_datetime} onChange={update("end_datetime")} required />

        <label>Capacity</label>
        <input type="number" min={1} value={form.capacity} onChange={update("capacity")} required />

        <button className="btn btn-primary btn-block" disabled={loading}>
          {loading ? "Creating..." : "Create event"}
        </button>
      </form>
    </div>
  );
}
