import React from 'react';
import { Link, useNavigate } from 'react-router-dom';
import '../styles/Navbar.css';

function Navbar({ user, onLogout }) {
  const navigate = useNavigate();

  const handleLogout = () => {
    onLogout();
    navigate('/login');
  };

  return (
    <nav className="navbar">
      <div className="navbar-container">
        <Link to="/tasks" className="navbar-brand">
          Task Manager
        </Link>
        <div className="navbar-menu">
          <Link to="/tasks" className="nav-link">
            Tasks
          </Link>
          <Link to="/profile" className="nav-link">
            Profile
          </Link>
          <span className="nav-username">{user?.username}</span>
          <button onClick={handleLogout} className="btn-logout">
            Logout
          </button>
        </div>
      </div>
    </nav>
  );
}

export default Navbar;
