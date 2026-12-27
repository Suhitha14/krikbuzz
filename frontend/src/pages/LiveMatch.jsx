
import { useEffect, useState } from "react";
import { Radio } from "lucide-react";
import API from "../services/api";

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

function LiveMatch() {
  const [match, setMatch] = useState(null);
  const [teams, setTeams] = useState([]);
  const [score, setScore] = useState(null);
  const [deliveries, setDeliveries] = useState([]);
  const [commentaries, setCommentaries] = useState({});
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    const fetchMatchData = async () => {
      try {
        const [matchResponse, teamResponse] = await Promise.all([
          API.get("/matches/"),
          API.get("/teams/")
        ]);

        const matches = matchResponse.data;
        setTeams(teamResponse.data);

        if (matches.length === 0) {
          setLoading(false);
          return;
        }

        const selectedMatch =
          matches.find(
            (item) => item.status?.toLowerCase() === "live"
          ) || matches[0];

        setMatch(selectedMatch);

        const [scoreResponse, deliveryResponse] = await Promise.all([
          API.get(`/matches/${selectedMatch.id}/score?innings=1`),
          API.get(`/matches/${selectedMatch.id}/deliveries?innings=1&since=0`)
        ]);

        setScore(scoreResponse.data);

        setDeliveries(
          Array.isArray(deliveryResponse.data)
            ? deliveryResponse.data
            : []
        );
      } catch (err) {
        console.error(err);
        setError("Unable to load live match information.");
      } finally {
        setLoading(false);
      }
    };

    fetchMatchData();
  }, []);

  // WebSocket for live ball and commentary updates
  useEffect(() => {
    if (!match?.id) return;

    const socket = new WebSocket(
  `wss://krikbuzz-backend-rj8g.onrender.com/ws?matchId=${match.id}&since=0`
);

    socket.onmessage = async (event) => {
      try {
        const data = JSON.parse(event.data);

        if (data.type === "ball") {
          const [scoreResponse, deliveryResponse] = await Promise.all([
            API.get(
              `/matches/${match.id}/score?innings=${data.innings || 1}`
            ),
            API.get(
              `/matches/${match.id}/deliveries?innings=1&since=0`
            )
          ]);

          if (data.innings === 1 || !data.innings) {
            setScore(scoreResponse.data);

            setDeliveries(
              Array.isArray(deliveryResponse.data)
                ? deliveryResponse.data
                : []
            );
          }
        }

        if (data.type === "commentary") {
          setCommentaries((previous) => ({
            ...previous,
            [data.seq]: data.commentary
          }));
        }
      } catch (err) {
        console.error("Live update error:", err);
      }
    };

    socket.onerror = (err) => {
      console.error("WebSocket error:", err);
    };

    return () => {
      socket.close();
    };
  }, [match?.id]);

  const team1 = teams.find(
    (team) => team.id === match?.team1_id
  );

  const team2 = teams.find(
    (team) => team.id === match?.team2_id
  );

  if (loading) {
    return (
      <div className="live-match-page">
        <header className="topbar">
          <div>
            <h2>Live Match</h2>
            <p>Follow every ball in real time.</p>
          </div>
        </header>

        <section className="match-card">
          <p>Loading match information...</p>
        </section>
      </div>
    );
  }

  if (error || !match) {
    return (
      <div className="live-match-page">
        <header className="topbar">
          <div>
            <h2>Live Match</h2>
            <p>Follow every ball in real time.</p>
          </div>
        </header>

        <section className="match-card">
          <p>{error || "No matches available."}</p>
        </section>
      </div>
    );
  }

  return (
    <div className="live-match-page">
      <header className="topbar">
        <div>
          <h2>Live Match</h2>
          <p>Follow every ball in real time.</p>
        </div>
      </header>

      {/* Match Scorecard */}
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

            <strong>
              {score ? `${score.runs}/${score.wickets}` : "--"}
            </strong>

            <small>{score?.overs ?? "0"} Overs</small>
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
            <strong>Yet to bat</strong>
            <small>Awaiting innings</small>
          </div>
        </div>

        <div className="match-footer">
          <span>{team1?.name || "Team 1"} batting</span>
          <span>Run Rate: {score?.run_rate ?? "--"}</span>

          <span className="live-badge">
            <Radio size={14} /> LIVE
          </span>
        </div>
      </section>

      {/* Match Statistics */}
      <section className="stats-grid">
        <div className="stat-card">
          <p>Current Run Rate</p>
          <h2>{score?.run_rate ?? "--"}</h2>
        </div>

        <div className="stat-card">
          <p>Wickets</p>
          <h2>{score?.wickets ?? "--"}</h2>
        </div>

        <div className="stat-card">
          <p>Overs</p>
          <h2>{score?.overs ?? "--"}</h2>
        </div>
      </section>

      {/* Ball-by-Ball Commentary */}
      <section className="stat-card commentary-section">
        <h3>Ball-by-Ball Commentary</h3>

        {deliveries.length === 0 ? (
          <p>No deliveries yet. Waiting for the first ball...</p>
        ) : (
          <div className="delivery-list">
            {[...deliveries].reverse().map((delivery, index) => {
              const sequence = delivery.seq ?? delivery.id;

              const runs =
                (delivery.batter_runs ?? 0) +
                (delivery.extra_runs ?? 0);

              const commentary =
                commentaries[sequence] || delivery.commentary;

              let result = `${runs} RUN${runs === 1 ? "" : "S"}`;
              let resultClass = "runs";

              if (delivery.wicket_type) {
                result = "WICKET";
                resultClass = "wicket";
              } else if (runs === 6) {
                result = "SIX";
                resultClass = "six";
              } else if (runs === 4) {
                result = "FOUR";
                resultClass = "four";
              } else if (runs === 0) {
                result = "DOT BALL";
                resultClass = "dot";
              }

              return (
                <div
                  className={`delivery-item ${
                    index === 0 ? "latest-delivery" : ""
                  }`}
                  key={sequence ?? index}
                >
                  <div className="delivery-top">
                    <strong>Ball {sequence ?? index + 1}</strong>

                    {index === 0 && (
                      <span className="latest-label">
                        LATEST
                      </span>
                    )}
                  </div>

                  <div className="delivery-result">
                    <span
                      className={`delivery-badge ${resultClass}`}
                    >
                      {result}
                    </span>
                  </div>

                  {commentary && (
                    <div className="delivery-commentary">
                      <span className="ai-label">
                        AI COMMENTARY
                      </span>

                      <p>{commentary}</p>
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        )}
      </section>
    </div>
  );
}

export default LiveMatch;
