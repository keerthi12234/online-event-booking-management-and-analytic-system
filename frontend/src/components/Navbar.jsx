import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export default function Navbar() {
  const { user, logout, isAdmin } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate("/login");
  };

  return (
    <nav className="navbar">
      <Link to="/" className="brand">EventHub</Link>
      <div className="nav-links">
        <Link to="/">Events</Link>
        {user && <Link to="/my-registrations">My Registrations</Link>}
        {user && <Link to="/create-event">Create Event</Link>}
        {isAdmin && <Link to="/admin">Admin Dashboard</Link>}
      </div>
      <div className="nav-auth">
        {user ? (
          <>
            <span className="nav-user">{user.full_name}</span>
            <button onClick={handleLogout} className="btn btn-ghost">Logout</button>
          </>
        ) : (
          <>
            <Link to="/login" className="btn btn-ghost">Login</Link>
            <Link to="/register" className="btn btn-primary">Sign up</Link>
          </>
        )}
      </div>
    </nav>
  );
}
