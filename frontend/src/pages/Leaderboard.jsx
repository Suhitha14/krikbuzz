
import { Trophy, Medal, Award } from "lucide-react";

function Leaderboard() {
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

      <section className="stat-card">
        <Trophy size={32} />
        <h2>Top Fans</h2>
        <p>Your leaderboard rankings will appear here.</p>

        <div className="stats-grid">
          <div className="stat-card">
            <Medal size={25} />
            <h3>1st Place</h3>
            <p>Top Predictor</p>
          </div>

          <div className="stat-card">
            <Award size={25} />
            <h3>Your Rank</h3>
            <p>Not available yet</p>
          </div>
        </div>
      </section>
    </>
  );
}

export default Leaderboard;

