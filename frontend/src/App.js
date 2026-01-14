import React, { useState } from "react";
import "./App.css";

const API_URL = process.env.REACT_APP_API_URL || "http://127.0.0.1:5000";

function App() {
  const [userId, setUserId] = useState("");
  const [movies, setMovies] = useState([]);
  const [profile, setProfile] = useState(null);
  const [loading, setLoading] = useState(false);
  const [loadingProfile, setLoadingProfile] = useState(false);
  const [error, setError] = useState("");
  const [profileError, setProfileError] = useState("");

  const validateUserId = (id) => {
    const numId = parseInt(id);
    return numId >= 1 && numId <= 943;
  };

  const getRecommendations = async () => {
    if (!userId.trim()) {
      setError("Please enter a User ID");
      return;
    }

    if (!validateUserId(userId)) {
      setError("User ID must be between 1 and 943");
      return;
    }

    setLoading(true);
    setError("");
    setMovies([]);

    try {
      const res = await fetch(`${API_URL}/ml-recommend/${userId.trim()}`);

      if (!res.ok) {
        const errorData = await res.json().catch(() => ({}));
        throw new Error(errorData.error || `HTTP ${res.status}: ${res.statusText}`);
      }

      const data = await res.json();
      
      if (data.recommendations && Array.isArray(data.recommendations)) {
        setMovies(data.recommendations);
        if (data.recommendations.length === 0) {
          setError("No recommendations found for this user. They may not have enough ratings.");
        }
      } else {
        // Handle legacy format (array of strings)
        setMovies(Array.isArray(data) ? data : []);
      }
    } catch (err) {
      if (err.message.includes("Failed to fetch") || err.message.includes("NetworkError")) {
        setError("Cannot connect to backend. Please ensure Flask is running on " + API_URL);
      } else {
        setError(err.message || "An error occurred while fetching recommendations");
      }
    } finally {
      setLoading(false);
    }
  };

  const getUserProfile = async () => {
    if (!userId.trim()) {
      setProfileError("Please enter a User ID");
      return;
    }

    if (!validateUserId(userId)) {
      setProfileError("User ID must be between 1 and 943");
      return;
    }

    setLoadingProfile(true);
    setProfileError("");
    setProfile(null);

    try {
      const res = await fetch(`${API_URL}/user-profile/${userId.trim()}`);

      if (!res.ok) {
        const errorData = await res.json().catch(() => ({}));
        throw new Error(errorData.error || `HTTP ${res.status}: ${res.statusText}`);
      }

      const data = await res.json();
      setProfile(data);
    } catch (err) {
      if (err.message.includes("Failed to fetch") || err.message.includes("NetworkError")) {
        setProfileError("Cannot connect to backend. Please ensure Flask is running.");
      } else {
        setProfileError(err.message || "An error occurred while fetching user profile");
      }
    } finally {
      setLoadingProfile(false);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === "Enter") {
      getRecommendations();
    }
  };

  return (
    <div className="container">
      <h1>🎬 Movie Recommendation System</h1>
      <p className="subtitle">Get personalized movie recommendations using collaborative filtering</p>

      <div className="input-box">
        <input
          type="number"
          placeholder="Enter User ID (1–943)"
          value={userId}
          onChange={(e) => {
            setUserId(e.target.value);
            setError("");
            setProfileError("");
          }}
          onKeyPress={handleKeyPress}
          min="1"
          max="943"
        />
        <div className="button-group">
          <button onClick={getRecommendations} disabled={loading}>
            {loading ? "Loading..." : "Get Recommendations"}
          </button>
          <button onClick={getUserProfile} disabled={loadingProfile} className="secondary">
            {loadingProfile ? "Loading..." : "View Profile"}
          </button>
        </div>
      </div>

      {profile && (
        <div className="profile-card">
          <h2>User Profile</h2>
          <div className="profile-info">
            <p><strong>User ID:</strong> {profile.user_id}</p>
            <p><strong>Movies Rated:</strong> {profile.movies_rated}</p>
            <p><strong>Average Rating:</strong> {profile.average_rating} / 5.0</p>
            {profile.top_genres && profile.top_genres.length > 0 && (
              <div>
                <strong>Top Genres:</strong>
                <div className="genre-tags">
                  {profile.top_genres.map((genre, idx) => (
                    <span key={idx} className="genre-tag">{genre}</span>
                  ))}
                </div>
              </div>
            )}
          </div>
        </div>
      )}

      {profileError && <p className="error">{profileError}</p>}

      {loading && <p className="loading">Loading recommendations...</p>}
      {error && <p className="error">{error}</p>}

      {movies.length > 0 && (
        <div className="recommendations-section">
          <h2>Recommended Movies ({movies.length})</h2>
          <ul className="movie-list">
            {movies.map((movie, index) => (
              <li key={index}>
                <span className="movie-number">{index + 1}</span>
                <span className="movie-title">{movie}</span>
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}

export default App;
