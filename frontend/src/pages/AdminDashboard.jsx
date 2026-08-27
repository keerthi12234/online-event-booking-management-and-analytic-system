import { useEffect, useState } from "react";
import {
  BarChart, Bar, LineChart, Line, PieChart, Pie, Cell,
  XAxis, YAxis, Tooltip, ResponsiveContainer, Legend,
} from "recharts";
import api from "../api/api";
import Loader from "../components/Loader";
import StatCard from "../components/StatCard";

const COLORS = ["#4f46e5", "#06b6d4", "#f59e0b", "#ef4444", "#10b981", "#8b5cf6"];

export default function AdminDashboard() {
  const [summary, setSummary] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.get("/analytics/summary").then((res) => setSummary(res.data)).finally(() => setLoading(false));
  }, []);

  if (loading) return <Loader label="Loading dashboard..." />;
  if (!summary) return <p className="error-text">Could not load analytics.</p>;

  const categoryData = Object.entries(summary.events_by_category).map(([name, value]) => ({ name, value }));
  const statusData = Object.entries(summary.registrations_by_status).map(([name, value]) => ({ name, value }));

  const exportUrl = (name) => `${api.defaults.baseURL}/analytics/export/${name}`;
  const authHeader = { headers: { Authorization: `Bearer ${localStorage.getItem("token")}` } };

  const downloadCsv = async (name) => {
    const res = await api.get(`/analytics/export/${name}`, { responseType: "blob" });
    const url = window.URL.createObjectURL(new Blob([res.data]));
    const link = document.createElement("a");
    link.href = url;
    link.setAttribute("download", `${name}_export.csv`);
    document.body.appendChild(link);
    link.click();
    link.remove();
  };

  return (
    <div className="page">
      <div className="page-header">
        <h1>Admin Dashboard</h1>
        <div className="button-row">
          <button className="btn btn-ghost" onClick={() => downloadCsv("users")}>Export Users CSV</button>
          <button className="btn btn-ghost" onClick={() => downloadCsv("events")}>Export Events CSV</button>
          <button className="btn btn-ghost" onClick={() => downloadCsv("registrations")}>Export Registrations CSV</button>
        </div>
      </div>

      <div className="stat-grid">
        <StatCard label="Total Users" value={summary.total_users} />
        <StatCard label="Total Events" value={summary.total_events} />
        <StatCard label="Active Events" value={summary.active_events} />
        <StatCard label="Total Registrations" value={summary.total_registrations} />
      </div>

      <div className="chart-grid">
        <div className="card chart-card">
          <h3>Events by Category</h3>
          <ResponsiveContainer width="100%" height={280}>
            <PieChart>
              <Pie data={categoryData} dataKey="value" nameKey="name" outerRadius={90} label>
                {categoryData.map((_, i) => <Cell key={i} fill={COLORS[i % COLORS.length]} />)}
              </Pie>
              <Tooltip />
              <Legend />
            </PieChart>
          </ResponsiveContainer>
        </div>

        <div className="card chart-card">
          <h3>Registrations by Status</h3>
          <ResponsiveContainer width="100%" height={280}>
            <BarChart data={statusData}>
              <XAxis dataKey="name" />
              <YAxis allowDecimals={false} />
              <Tooltip />
              <Bar dataKey="value" fill="#4f46e5" radius={[6, 6, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>

        <div className="card chart-card">
          <h3>Registration Trend (30 days)</h3>
          <ResponsiveContainer width="100%" height={280}>
            <LineChart data={summary.registration_trend_30d}>
              <XAxis dataKey="date" />
              <YAxis allowDecimals={false} />
              <Tooltip />
              <Line type="monotone" dataKey="count" stroke="#06b6d4" strokeWidth={2} />
            </LineChart>
          </ResponsiveContainer>
        </div>

        <div className="card chart-card">
          <h3>Top Events by Registrations</h3>
          <ResponsiveContainer width="100%" height={280}>
            <BarChart data={summary.top_events} layout="vertical">
              <XAxis type="number" allowDecimals={false} />
              <YAxis type="category" dataKey="title" width={160} />
              <Tooltip />
              <Bar dataKey="registrations" fill="#10b981" radius={[0, 6, 6, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div className="card">
        <h3>Power BI Integration</h3>
        <p className="muted">
          For a full Power BI report with DAX measures, connect Power BI Desktop
          directly to the MySQL database (recommended) or import the CSV exports
          above. See <code>/powerbi/connection_guide.md</code> and
          <code> /powerbi/dax_measures.md</code> in the project folder for step-by-step instructions.
        </p>
      </div>
    </div>
  );
}
