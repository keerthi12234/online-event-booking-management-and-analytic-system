import { useEffect, useState } from "react";
import api from "../api/api";
import Loader from "../components/Loader";
import RegistrationTable from "../components/RegistrationTable";

export default function MyRegistrations() {
  const [registrations, setRegistrations] = useState([]);
  const [loading, setLoading] = useState(true);

  const load = () => {
    setLoading(true);
    api.get("/registrations/mine").then((res) => setRegistrations(res.data)).finally(() => setLoading(false));
  };

  useEffect(load, []);

  const handleCancel = async (eventId) => {
    await api.delete(`/registrations/${eventId}`);
    load();
  };

  if (loading) return <Loader />;

  return (
    <div className="page">
      <h1>My Registrations</h1>
      <div className="card">
        <RegistrationTable registrations={registrations} onCancel={handleCancel} showEvent />
      </div>
    </div>
  );
}
