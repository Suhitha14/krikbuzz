
import { useEffect, useState } from "react";
import { ChevronRight } from "lucide-react";
import { Link } from "react-router-dom";
import API from "../services/api";
import "../App.css";

const countryFlags = {
  IND: "in",
  AUS: "au",
  ENG: "gb-eng",
  SA: "za",
  NZ: "nz",
  PAK: "pk",
  SL: "lk",
  BAN: "bd",
  AFG: "af",
  WI: "jm",
  ZIM: "zw",
  IRE: "ie",
  NED: "nl",
  NEP: "np",
  SCO: "gb-sct",
  USA: "us",
  UAE: "ae",
  OMA: "om",
  CAN: "ca"
};

const getFlag = (team) => {
  const countryCode = countryFlags[team?.short_name];

  return countryCode
    ? `https://flagcdn.com/w160/${countryCode}.png`
    : null;
};

function Dashboard() {
  const [match, setMatch] = useState(null);
  const [teams, setTeams] = useState([]);
  const [score, setScore] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    const fetchDashboardData = async () => {
      try {
        const [matchResponse, teamResponse] = await Promise.all([
          API.get("/matches/"),
          API.get("/teams/")
        ]);

        const matches = matchResponse.data;
        const allTeams = teamResponse.data;

        setTeams(allTeams);

        if (matches.length > 0) {
          const selectedMatch =
            matches.find(
              (item) => item.status?.toLowerCase() === "live"
            ) || matches[0];

          setMatch(selectedMatch);

          const scoreResponse = await API.get(
            `/matches/${selectedMatch.id}/score`
          );

          setScore(scoreResponse.data);
        }
      } catch (err) {
        setError("Unable to load match information.");
        console.error(err);
      } finally {
        setLoading(false);
      }
    };

    fetchDashboardData();
  }, []);

  // WebSocket connection for live score updates
  useEffect(() => {
    if (!match?.id) return;

    const socket = new WebSocket(
  `wss://krikbuzz-backend-rj8g.onrender.com/ws?matchId=${match.id}&since=0`
);

    socket.onmessage = async (event) => {
      try {
        const data = JSON.parse(event.data);

        if (data.type === "ball") {
          const response = await API.get(
            `/matches/${match.id}/score?innings=${data.innings || 1}`
          );

          if (data.innings === 1 || !data.innings) {
            setScore(response.data);
          }
        }
      } catch (err) {
        console.error("Unable to update live score:", err);
      }
    };

    socket.onerror = (err) => {
      console.error("WebSocket connection error:", err);
    };

    return () => {
      socket.close();
    };
  }, [match?.id]);

  const team1 = teams.find((team) => team.id === match?.team1_id);
  const team2 = teams.find((team) => team.id === match?.team2_id);

  return (
    <>
      <header className="topbar">
        <div>
          <h2>Dashboard</h2>
          <p>Welcome to your cricket match centre.</p>
        </div>
      </header>

      <section className="welcome-section">
        <div>
          <p className="eyebrow">YOUR CRICKET EXPERIENCE</p>
          <h1>Every ball. Every moment.</h1>
          <p>Follow the action, make predictions and enjoy the game.</p>
        </div>
      </section>

      <section className="section-heading">
        <div>
          <h2>Featured Match</h2>
          <p>Follow the action live</p>
        </div>

        {match?.status?.toLowerCase() === "live" && (
          <span className="live-badge">
            <span className="live-dot"></span> LIVE
          </span>
        )}
      </section>

      {loading ? (
        <section className="match-card">
          <p>Loading match information...</p>
        </section>
      ) : error ? (
        <section className="match-card">
          <p>{error}</p>
        </section>
      ) : match ? (
        <section className="match-card">
          <div className="match-info">
            <span>{match.match_type || "CRICKET MATCH"}</span>
            <span>{match.venue || "Venue not available"}</span>
          </div>

          <div className="teams">
            <div className="team">
              <div className="team-flag">
                {getFlag(team1) ? (
                  <img
                    src={getFlag(team1)}
                    alt={`${team1.name} flag`}
                  />
                ) : (
                  "🏏"
                )}
              </div>

              <h3>{team1?.name || "Team 1"}</h3>

              {score ? (
                <>
                  <strong>{score.runs}/{score.wickets}</strong>
                  <small>{score.overs} Overs</small>
                </>
              ) : (
                <strong>Yet to play</strong>
              )}
            </div>

            <div className="vs">VS</div>

            <div className="team">
              <div className="team-flag">
                {getFlag(team2) ? (
                  <img
                    src={getFlag(team2)}
                    alt={`${team2.name} flag`}
                  />
                ) : (
                  "🏏"
                )}
              </div>

              <h3>{team2?.name || "Team 2"}</h3>
              <strong>--</strong>
              <small>Awaiting innings</small>
            </div>
          </div>

          <div className="match-footer">
            <span>{match.status || "Scheduled"}</span>
            <span>Run Rate: {score?.run_rate ?? "--"}</span>

            <Link to="/live" className="view-match">
              View Match <ChevronRight size={17} />
            </Link>
          </div>
        </section>
      ) : (
        <section className="match-card">
          <h3>No matches available</h3>
          <p>Match information will appear here when a match is created.</p>
        </section>
      )}
    </>
  );
}

export default Dashboard;
