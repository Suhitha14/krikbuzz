
import { useEffect, useState } from "react";
import { Target, Clock, CheckCircle } from "lucide-react";
import API from "../services/api";

function Predictions() {
  const [match, setMatch] = useState(null);
  const [score, setScore] = useState(null);
  const [predictions, setPredictions] = useState([]);
  const [selectedBucket, setSelectedBucket] = useState("");
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  const buckets = ["0-5", "6-10", "11+"];

  const getNextOver = (overs) => {
    const parts = String(overs ?? "0.0").split(".");
    const completedOvers = Number(parts[0]) || 0;
    const balls = Number(parts[1]) || 0;

    return completedOvers + (balls > 0 ? 2 : 1);
  };

  const fetchPredictionData = async (matchId) => {
    try {
      const scoreResponse = await API.get(
        `/matches/${matchId}/score?innings=1`
      );

      setScore(scoreResponse.data);
    } catch (err) {
      console.error("Score API error:", err);
      setError("Unable to load match score.");
    }

    try {
      console.log("Selected match ID:", matchId);

      const predictionResponse = await API.get(
        `/matches/${matchId}/predictions/me`
      );

      console.log("Fetched predictions:", predictionResponse.data);

      setPredictions((previous) => {
  console.log("Previous predictions:", previous);
  console.log("New predictions from API:", predictionResponse.data);
  return predictionResponse.data;
});
    } catch (err) {
      console.error("Predictions API error:", err);
      setError("Unable to load your predictions.");
    }
  };

  useEffect(() => {
    const fetchData = async () => {
      try {
        const response = await API.get("/matches/");
        const matches = response.data;

        if (matches.length > 0) {
          const selectedMatch =
            matches.find(
              (item) => item.status?.toLowerCase() === "live"
            ) || matches[0];

          console.log("Selected match:", selectedMatch);

          setMatch(selectedMatch);
          await fetchPredictionData(selectedMatch.id);
        }
      } catch (err) {
        console.error("Match API error:", err);
        setError("Unable to load prediction information.");
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, []);

  const nextOver = getNextOver(score?.overs);

  const handlePrediction = async () => {
    if (!selectedBucket || !match) return;

    setSubmitting(true);
    setMessage("");
    setError("");

    try {
      await API.post(`/matches/${match.id}/predictions`, {
        innings: 1,
        over_number: nextOver,
        predicted_bucket: selectedBucket
      });

      setMessage("Your prediction has been submitted successfully!");
      setSelectedBucket("");

      await fetchPredictionData(match.id);
    } catch (err) {
      setError(
        err.response?.data?.detail || "Unable to submit prediction."
      );
    } finally {
      setSubmitting(false);
    }
  };

  const existingPrediction = predictions.find(
    (prediction) =>
      prediction.innings === 1 &&
      prediction.over_number === nextOver
  );

  return (
    <>
      <header className="topbar">
        <div>
          <h2>Predictions</h2>
          <p>Make your predictions and earn points.</p>
        </div>
      </header>

      <section className="welcome-section">
        <div>
          <p className="eyebrow">PREDICT THE GAME</p>
          <h1>Can you predict the next over?</h1>
          <p>Choose a runs range and test your cricket knowledge.</p>
        </div>
      </section>

      <section className="stat-card prediction-panel">
        <Target size={28} />

        <h2>Over Prediction</h2>
        <p>Predict the total runs scored in the next over.</p>

        {loading ? (
          <p>Loading prediction information...</p>
        ) : !match ? (
          <p>No matches available for predictions.</p>
        ) : (
          <>
            <p className="prediction-over">
              <strong>Over {nextOver}</strong>
            </p>

            <div className="prediction-options">
              {buckets.map((bucket) => (
                <button
                  key={bucket}
                  type="button"
                  className={`prediction-option ${
                    selectedBucket === bucket ? "selected" : ""
                  }`}
                  onClick={() => {
                    setSelectedBucket(bucket);
                    setMessage("");
                    setError("");
                  }}
                >
                  <h2>{bucket}</h2>
                  <p>Runs</p>
                </button>
              ))}
            </div>

            {existingPrediction ? (
              <p className="prediction-status">
                <CheckCircle size={16} />
                Your prediction: {existingPrediction.predicted_bucket}
              </p>
            ) : (
              <button
                className="view-match"
                type="button"
                onClick={handlePrediction}
                disabled={!selectedBucket || submitting}
              >
                {submitting ? "Submitting..." : "Submit Prediction"}
              </button>
            )}

            {message && (
              <p className="prediction-message success-message">
                {message}
              </p>
            )}

            {error && (
              <p className="prediction-message error-message">
                {error}
              </p>
            )}

            <p className="prediction-lock">
              <Clock size={15} />
              Predictions lock when the over starts.
            </p>
          </>
        )}
      </section>

      <section className="stat-card commentary-section">
        <h3>My Predictions</h3>

        {predictions.length === 0 ? (
          <p>You haven't submitted any predictions yet.</p>
        ) : (
          predictions.map((prediction) => (
            <div className="delivery-item" key={prediction.id}>
              <strong>Over {prediction.over_number}</strong>
              <p>Prediction: {prediction.predicted_bucket} runs</p>
              <p>Points: {prediction.points}</p>
            </div>
          ))
        )}
      </section>
    </>
  );
}

export default Predictions;
