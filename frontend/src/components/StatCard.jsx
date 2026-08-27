/**
 * Small KPI tile used across the admin dashboard. Deliberately
 * generic (label + value + optional hint) so it's reusable for
 * any metric without a new component per stat.
 */
export default function StatCard({ label, value, hint }) {
  return (
    <div className="card stat-card">
      <p className="stat-label">{label}</p>
      <p className="stat-value">{value}</p>
      {hint && <p className="stat-hint">{hint}</p>}
    </div>
  );
}
