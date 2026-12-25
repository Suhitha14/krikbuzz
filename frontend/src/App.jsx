
import { BrowserRouter, Routes, Route, NavLink, useNavigate } from "react-router-dom";
import { useState } from "react";

import {
  LayoutDashboard,
  Radio,
  Trophy,
  Target,
  MessageCircle,
  Bot,
  LogOut,
  UserPlus
} from "lucide-react";

import Dashboard from "./pages/Dashboard";
import LiveMatch from "./pages/LiveMatch";
import Predictions from "./pages/Predictions";
import Leaderboard from "./pages/Leaderboard";
import FanChat from "./pages/FanChat";
import AskMatch from "./pages/AskMatch";
import Register from "./pages/Register";
import Login from "./pages/Login";

import "./App.css";

function MainLayout() {
  const navigate = useNavigate();

  const [isLoggedIn, setIsLoggedIn] = useState(
    !!sessionStorage.getItem("token")
  );

  const handleLogout = () => {
    sessionStorage.removeItem("token");
    setIsLoggedIn(false);
    navigate("/");
  };

  return (
    <div className="app">
      <aside className="sidebar">
        <h2 className="logo">KRIK<span>BUZZ</span></h2>
        <p className="logo-subtitle">LIVE CRICKET CENTRE</p>

        <nav>
          <p className="nav-heading">MENU</p>

          <NavLink to="/" end className="nav-link">
            <LayoutDashboard size={19} /> Dashboard
          </NavLink>

          <NavLink to="/live" className="nav-link">
            <Radio size={19} /> Live Matches
          </NavLink>

          <NavLink to="/predictions" className="nav-link">
            <Target size={19} /> Predictions
          </NavLink>

          <NavLink to="/leaderboard" className="nav-link">
            <Trophy size={19} /> Leaderboard
          </NavLink>

          <NavLink to="/chat" className="nav-link">
            <MessageCircle size={19} /> Fan Chat
          </NavLink>

          <NavLink to="/ask-match" className="nav-link">
            <Bot size={19} /> Ask the Match
          </NavLink>
        </nav>

        <div className="sidebar-bottom">
          {isLoggedIn ? (
            <button className="nav-link" onClick={handleLogout}>
              <LogOut size={19} /> Logout
            </button>
          ) : (
            <>
              <NavLink to="/login" className="nav-link">
                <LogOut size={19} /> Login
              </NavLink>

              <NavLink to="/register" className="nav-link">
                <UserPlus size={19} /> Register
              </NavLink>
            </>
          )}
        </div>
      </aside>

      <main className="main-content">
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/live" element={<LiveMatch />} />
          <Route path="/predictions" element={<Predictions />} />
          <Route path="/leaderboard" element={<Leaderboard />} />
          <Route path="/chat" element={<FanChat />} />
          <Route path="/ask-match" element={<AskMatch />} />
        </Routes>
      </main>
    </div>
  );
}

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/login" element={<Login />} />
        <Route path="/register" element={<Register />} />
        <Route path="/*" element={<MainLayout />} />
      </Routes>
    </BrowserRouter>
  );
}

export default App;
