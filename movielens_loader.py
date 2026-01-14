import os
import logging
from database import get_database

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "ml-100k")

# Get database connection
db = get_database()

def load_movielens_data():
    """Load MovieLens 100k dataset into MongoDB."""
    try:
        logger.info("Clearing old data...")
        db.movies.delete_many({})
        db.ratings.delete_many({})

        # ---------- LOAD MOVIES (BULK) ----------
        logger.info("Loading movies...")
        movies_bulk = []
        movies_file = os.path.join(DATA_DIR, "u.item")

        if not os.path.exists(movies_file):
            raise FileNotFoundError(f"Movies file not found: {movies_file}")

        with open(movies_file, encoding="latin-1") as f:
            for line in f:
                parts = line.strip().split("|")
                if len(parts) >= 2:
                    movies_bulk.append({
                        "movie_id": parts[0],
                        "title": parts[1]
                    })

        if movies_bulk:
            db.movies.insert_many(movies_bulk)
            logger.info(f"Inserted {len(movies_bulk)} movies")
        else:
            logger.warning("No movies to insert")

        # ---------- LOAD RATINGS (BULK) ----------
        logger.info("Loading ratings...")
        ratings_bulk = []
        ratings_file = os.path.join(DATA_DIR, "u.data")

        if not os.path.exists(ratings_file):
            raise FileNotFoundError(f"Ratings file not found: {ratings_file}")

        with open(ratings_file) as f:
            for line in f:
                parts = line.strip().split("\t")
                if len(parts) >= 3:
                    user_id, movie_id, rating = parts[0], parts[1], parts[2]
                    try:
                        ratings_bulk.append({
                            "user_id": user_id,
                            "movie_id": movie_id,
                            "rating": int(rating)
                        })
                    except ValueError:
                        logger.warning(f"Invalid rating value: {rating}")

        if ratings_bulk:
            db.ratings.insert_many(ratings_bulk)
            logger.info(f"Inserted {len(ratings_bulk)} ratings")
        else:
            logger.warning("No ratings to insert")

        logger.info("✅ MovieLens data loaded successfully")
        return True
        
    except Exception as e:
        logger.error(f"Error loading MovieLens data: {e}")
        raise


if __name__ == "__main__":
    load_movielens_data()
