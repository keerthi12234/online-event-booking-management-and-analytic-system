/**
 * Reusable roster/registration table. Used both on the event
 * detail page (organizer roster) and "my registrations" page,
 * with an optional onCancel handler for the attendee's own view.
 */
export default function RegistrationTable({ registrations, onCancel, showEvent = false }) {
  if (!registrations.length) {
    return <p className="muted">No registrations yet.</p>;
  }

  return (
    <table className="table">
      <thead>
        <tr>
          {showEvent && <th>Event</th>}
          <th>Attendee</th>
          <th>Status</th>
          <th>Registered</th>
          {onCancel && <th></th>}
        </tr>
      </thead>
      <tbody>
        {registrations.map((r) => (
          <tr key={r.id}>
            {showEvent && <td>{r.event_title}</td>}
            <td>{r.attendee_name || r.attendee_email}</td>
            <td><span className={`badge status-${r.status}`}>{r.status}</span></td>
            <td>{new Date(r.registered_at).toLocaleDateString()}</td>
            {onCancel && (
              <td>
                {r.status !== "cancelled" && (
                  <button className="btn btn-ghost btn-small" onClick={() => onCancel(r.event_id)}>
                    Cancel
                  </button>
                )}
              </td>
            )}
          </tr>
        ))}
      </tbody>
    </table>
  );
}
