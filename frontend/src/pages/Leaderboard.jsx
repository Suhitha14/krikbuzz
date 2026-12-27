
import { useEffect, useState } from "react";
import { Trophy, Medal, Award } from "lucide-react";
import API from "../services/api";

function Leaderboard() {
  const [match, setMatch] = useState(null);
  const [leaderboard, setLeaderboard] = useState([]);
  const [currentUser, setCurrentUser] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    const fetchLeaderboard = async () => {
      try {
        const response = await API.get("/matches/");
        const matches = response.data;

        try {
          const userResponse = await API.get("/auth/me");
          setCurrentUser(userResponse.data);
        } catch (userError) {
          console.error("Current user API error:", userError);
          setCurrentUser(null);
        }

        if (matches.length === 0) {
          setLoading(false);
          return;
        }

        const selectedMatch =
          matches.find(
            (item) => item.status?.toLowerCase() === "live"
          ) || matches[0];

        setMatch(selectedMatch);

        const leaderboardResponse = await API.get(
          `/matches/${selectedMatch.id}/leaderboard`
        );

        setLeaderboard(
          Array.isArray(leaderboardResponse.data)
            ? leaderboardResponse.data
            : []
        );
      } catch (err) {
        console.error("Leaderboard API error:", err);
        setError("Unable to load leaderboard.");
      } finally {
        setLoading(false);
      }
    };

    fetchLeaderboard();
  }, []);

  // WebSocket connection for automatic leaderboard updates
  useEffect(() => {
    if (!match?.id) return;

    const socket = new WebSocket(
  `wss://krikbuzz-backend-rj8g.onrender.com/ws?matchId=${match.id}&since=0`
);

    socket.onopen = () => {
      console.log("Leaderboard WebSocket connected!");
    };

    socket.onmessage = async (event) => {
      console.log("WebSocket message received:", event.data);

      try {
        const data = JSON.parse(event.data);

        if (data.type === "leaderboard_update") {
          console.log("Leaderboard update received!");

          const response = await API.get(
            `/matches/${match.id}/leaderboard`
          );

          setLeaderboard(
            Array.isArray(response.data)
              ? response.data
              : []
          );

          console.log("Leaderboard refreshed successfully!");
        }
      } catch (err) {
        console.error("Unable to update leaderboard:", err);
      }
    };

    socket.onerror = (err) => {
      console.error("Leaderboard WebSocket error:", err);
    };

    socket.onclose = () => {
      console.log("Leaderboard WebSocket disconnected.");
    };

    return () => {
      socket.close();
    };
  }, [match?.id]);

  return (
    <>
      <header className="topbar">
        <div>
          <h2>Leaderboard</h2>
          <p>See how you rank against other cricket fans.</p>
        </div>
      </header>

      <section className="welcome-section">
        <div>
          <p className="eyebrow">FAN CHAMPIONSHIP</p>
          <h1>Predict. Score. Win.</h1>
          <p>Earn points with accurate match predictions.</p>
        </div>
      </section>

      <section className="leaderboard-card">
        <div className="leaderboard-heading">
          <div className="leaderboard-title-icon">
            <Trophy size={26} />
          </div>

          <div>
            <h2>Top Fans</h2>
            <p>Compete with fans and climb the rankings.</p>
          </div>
        </div>

        {loading ? (
          <p className="leaderboard-message">
            Loading leaderboard...
          </p>
        ) : error ? (
          <p className="leaderboard-message">{error}</p>
        ) : !match ? (
          <p className="leaderboard-message">
            No matches available.
          </p>
        ) : leaderboard.length === 0 ? (
          <p className="leaderboard-message">
            No predictions have been submitted yet.
          </p>
        ) : (
          <>
            <div className="leaderboard-match">
              <span className="live-dot"></span>
              Match ID: {match.id}
            </div>

            <div className="leaderboard-list">
              {leaderboard.map((user) => {
                const isCurrentUser =
                  currentUser &&
                  String(currentUser.id) === String(user.user_id);

                return (
                  <div
                    className={`leaderboard-row ${
                      isCurrentUser ? "current-user" : ""
                    }`}
                    key={user.user_id}
                  >
                    <div className={`rank-badge rank-${user.rank}`}>
                      {user.rank === 1 ? (
                        <Trophy size={23} />
                      ) : user.rank === 2 ? (
                        <Medal size={23} />
                      ) : user.rank === 3 ? (
                        <Award size={23} />
                      ) : (
                        <span>{user.rank}</span>
                      )}
                    </div>

                    <div className="leaderboard-user-info">
                      <div className="leaderboard-name">
                        <strong>{user.username}</strong>

                        {isCurrentUser && (
                          <span className="you-label">YOU</span>
                        )}
                      </div>

                      <span className="leaderboard-rank">
                        Rank #{user.rank}
                      </span>
                    </div>

                    <div className="points-badge">
                      <strong>{user.total_points}</strong>
                      <span>PTS</span>
                    </div>
                  </div>
                );
              })}
            </div>
          </>
        )}
      </section>
    </>
  );
}

export default Leaderboard;
