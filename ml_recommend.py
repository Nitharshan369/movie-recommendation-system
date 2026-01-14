import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity
import logging
from database import get_database
from config import config

logger = logging.getLogger(__name__)

# Get database connection
db = get_database()

# ---------------- GENRE COLUMNS (MovieLens 100k) ----------------

GENRE_COLUMNS = [
    "Action", "Adventure", "Animation", "Children's", "Comedy", "Crime",
    "Documentary", "Drama", "Fantasy", "Film-Noir", "Horror", "Musical",
    "Mystery", "Romance", "Sci-Fi", "Thriller", "War", "Western"
]

# ---------------- GENRE COLUMNS (MovieLens 100k) ----------------

GENRE_COLUMNS = [
    "Action", "Adventure", "Animation", "Children's", "Comedy", "Crime",
    "Documentary", "Drama", "Fantasy", "Film-Noir", "Horror", "Musical",
    "Mystery", "Romance", "Sci-Fi", "Thriller", "War", "Western"
]

# ---------------- MOVIE RECOMMENDER ----------------

def recommend_movies(user_id, top_n=None, k_neighbors=None):
    """
    User-based collaborative filtering using cosine similarity.
    
    Args:
        user_id: User ID to get recommendations for
        top_n: Number of recommendations to return (default from config)
        k_neighbors: Number of similar users to consider (default from config)
        
    Returns:
        List of recommended movie titles
        
    Raises:
        ValueError: If user_id is invalid
        Exception: If database query fails
    """
    if top_n is None:
        top_n = config.DEFAULT_TOP_N
    if k_neighbors is None:
        k_neighbors = config.DEFAULT_K_NEIGHBORS
    
    try:
        # Validate user_id
        if not user_id or not str(user_id).strip():
            raise ValueError("user_id cannot be empty")
        
        user_id = str(user_id).strip()
        
        ratings = list(db.ratings.find({}, {"_id": 0}))
        df = pd.DataFrame(ratings)

        if df.empty:
            logger.warning("No ratings found in database")
            return []

        # Build user-movie matrix
        matrix = df.pivot_table(
            index="user_id",
            columns="movie_id",
            values="rating",
            fill_value=0
        )

        if user_id not in matrix.index:
            logger.warning(f"User {user_id} not found in ratings")
            return []

        # Compute cosine similarity between users
        similarity = cosine_similarity(matrix)
        sim_df = pd.DataFrame(similarity, index=matrix.index, columns=matrix.index)

        # Find nearest neighbors (excluding self)
        neighbors = (
            sim_df[user_id]
            .drop(user_id)
            .sort_values(ascending=False)
            .head(k_neighbors)
        )

        # Movies already rated by user
        seen_movies = set(
            df[df["user_id"] == user_id]["movie_id"]
        )

        scores = {}

        # Aggregate neighbor ratings
        for neighbor_id, sim_score in neighbors.items():
            neighbor_ratings = df[df["user_id"] == neighbor_id]

            for _, row in neighbor_ratings.iterrows():
                movie_id = row["movie_id"]

                if movie_id in seen_movies:
                    continue

                scores[movie_id] = scores.get(movie_id, 0) + sim_score * row["rating"]

        # Rank movies
        ranked_movies = sorted(scores.items(), key=lambda x: x[1], reverse=True)

        # Fetch movie titles (bulk query for better performance)
        movie_ids = [movie_id for movie_id, _ in ranked_movies[:top_n]]
        movies_dict = {
            movie["movie_id"]: movie["title"]
            for movie in db.movies.find({"movie_id": {"$in": movie_ids}})
        }

        recommendations = [
            movies_dict.get(movie_id, f"Movie {movie_id}")
            for movie_id in movie_ids
            if movie_id in movies_dict
        ]

        logger.info(f"Generated {len(recommendations)} recommendations for user {user_id}")
        return recommendations
        
    except Exception as e:
        logger.error(f"Error generating recommendations for user {user_id}: {e}")
        raise


# ---------------- USER PROFILE ----------------

def get_user_profile(user_id, top_n_genres=3):
    """
    Builds a user profile using genre-weighted ratings.
    
    Args:
        user_id: User ID to get profile for
        top_n_genres: Number of top genres to return
        
    Returns:
        Dictionary with user profile data or None if user not found
        
    Raises:
        ValueError: If user_id is invalid
        Exception: If database query fails
    """
    try:
        # Validate user_id
        if not user_id or not str(user_id).strip():
            raise ValueError("user_id cannot be empty")
        
        user_id = str(user_id).strip()
        
        ratings = list(db.ratings.find({"user_id": user_id}, {"_id": 0}))

        if not ratings:
            logger.warning(f"No ratings found for user {user_id}")
            return None

        movies_rated = len(ratings)
        avg_rating = round(
            sum(r["rating"] for r in ratings) / movies_rated,
            2
        )

        # Bulk fetch movies for better performance
        movie_ids = [r["movie_id"] for r in ratings]
        movies_dict = {
            movie["movie_id"]: movie
            for movie in db.movies.find({"movie_id": {"$in": movie_ids}})
        }

        genre_scores = {}

        for r in ratings:
            movie = movies_dict.get(r["movie_id"])

            if not movie:
                continue

            for genre in GENRE_COLUMNS:
                if movie.get(genre, 0) == 1:
                    genre_scores[genre] = genre_scores.get(genre, 0) + r["rating"]

        top_genres = sorted(
            genre_scores.items(),
            key=lambda x: x[1],
            reverse=True
        )

        top_genres = [g[0] for g in top_genres[:top_n_genres]]

        profile = {
            "user_id": user_id,
            "movies_rated": movies_rated,
            "average_rating": avg_rating,
            "top_genres": top_genres
        }
        
        logger.info(f"Generated profile for user {user_id}")
        return profile
        
    except Exception as e:
        logger.error(f"Error generating profile for user {user_id}: {e}")
        raise


# ---------------- LOCAL TEST ----------------

if __name__ == "__main__":
    print("User 1 recommendations:", recommend_movies("1"))
    print("User 10 profile:", get_user_profile("10"))
