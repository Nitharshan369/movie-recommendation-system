from flask import Flask, jsonify, request
from flask_cors import CORS
import logging
from ml_recommend import recommend_movies, get_user_profile
from config import config
from pymongo.errors import ConnectionFailure

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app, origins=config.CORS_ORIGINS)


def validate_user_id(user_id):
    """
    Validate user_id parameter.
    
    Args:
        user_id: User ID to validate
        
    Returns:
        Tuple (is_valid, error_message)
    """
    if not user_id or not str(user_id).strip():
        return False, "User ID cannot be empty"
    
    try:
        user_id_int = int(user_id)
        if user_id_int < 1:
            return False, "User ID must be a positive integer"
        # MovieLens 100k has users 1-943
        if user_id_int > 943:
            return False, "User ID exceeds maximum (943)"
    except ValueError:
        return False, "User ID must be a valid integer"
    
    return True, None


@app.route("/")
def home():
    """Health check endpoint."""
    return jsonify({
        "status": "Movie Recommendation API running",
        "version": "1.0.0"
    })


@app.route("/ml-recommend/<user_id>")
def ml_recommend(user_id):
    """
    Get movie recommendations for a user.
    
    Query parameters:
        top_n (int): Number of recommendations (default: 5)
        k_neighbors (int): Number of similar users (default: 10)
    """
    try:
        # Validate user_id
        is_valid, error_msg = validate_user_id(user_id)
        if not is_valid:
            return jsonify({"error": error_msg}), 400
        
        # Get optional parameters
        top_n = request.args.get("top_n", type=int)
        k_neighbors = request.args.get("k_neighbors", type=int)
        
        # Validate optional parameters
        if top_n is not None and (top_n < 1 or top_n > 50):
            return jsonify({"error": "top_n must be between 1 and 50"}), 400
        
        if k_neighbors is not None and (k_neighbors < 1 or k_neighbors > 100):
            return jsonify({"error": "k_neighbors must be between 1 and 100"}), 400
        
        recommendations = recommend_movies(
            user_id,
            top_n=top_n,
            k_neighbors=k_neighbors
        )
        
        return jsonify({
            "user_id": user_id,
            "recommendations": recommendations,
            "count": len(recommendations)
        })
        
    except ConnectionFailure:
        logger.error("Database connection failed")
        return jsonify({
            "error": "Database connection failed. Please check your configuration."
        }), 503
        
    except ValueError as e:
        logger.warning(f"Invalid input: {e}")
        return jsonify({"error": str(e)}), 400
        
    except Exception as e:
        logger.error(f"Unexpected error in ml_recommend: {e}", exc_info=True)
        return jsonify({
            "error": "An unexpected error occurred while generating recommendations"
        }), 500


@app.route("/user-profile/<user_id>")
def user_profile(user_id):
    """
    Get user profile information.
    
    Query parameters:
        top_n_genres (int): Number of top genres to return (default: 3)
    """
    try:
        # Validate user_id
        is_valid, error_msg = validate_user_id(user_id)
        if not is_valid:
            return jsonify({"error": error_msg}), 400
        
        # Get optional parameter
        top_n_genres = request.args.get("top_n_genres", default=3, type=int)
        
        if top_n_genres < 1 or top_n_genres > 18:
            return jsonify({"error": "top_n_genres must be between 1 and 18"}), 400
        
        profile = get_user_profile(user_id, top_n_genres=top_n_genres)

        if not profile:
            return jsonify({"error": "User not found"}), 404

        return jsonify(profile)
        
    except ConnectionFailure:
        logger.error("Database connection failed")
        return jsonify({
            "error": "Database connection failed. Please check your configuration."
        }), 503
        
    except ValueError as e:
        logger.warning(f"Invalid input: {e}")
        return jsonify({"error": str(e)}), 400
        
    except Exception as e:
        logger.error(f"Unexpected error in user_profile: {e}", exc_info=True)
        return jsonify({
            "error": "An unexpected error occurred while fetching user profile"
        }), 500


@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors."""
    return jsonify({"error": "Endpoint not found"}), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors."""
    logger.error(f"Internal server error: {error}")
    return jsonify({"error": "Internal server error"}), 500


if __name__ == "__main__":
    app.run(
        host=config.FLASK_HOST,
        port=config.FLASK_PORT,
        debug=config.FLASK_DEBUG
    )
