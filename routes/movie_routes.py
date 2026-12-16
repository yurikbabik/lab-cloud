from flask import Blueprint, jsonify, request

from routes.errors import error_response
from services.movie_service import MovieService

movie_bp = Blueprint("movie_bp", __name__)
service = MovieService()


@movie_bp.route("/", methods=["GET"])
def get_movies():
    try:
        year = request.args.get("year", type=int)
        title = request.args.get("title")
        
        if year:
            movies = service.get_movies_by_year(year)
        elif title:
            movies = service.search_movies(title)
        else:
            movies = service.get_movies()
        
        return jsonify(movies), 200
    except Exception as e:
        return error_response(e)


@movie_bp.route("/<int:movie_id>", methods=["GET"])
def get_movie(movie_id):
    try:
        movie = service.get_movie_by_id(movie_id)
        if movie:
            return jsonify(movie), 200
        else:
            return jsonify({"error": "Movie not found"}), 404
    except Exception as e:
        return error_response(e)


@movie_bp.route("/", methods=["POST"])
def add_movie():
    try:
        movie_id = service.add_movie(request.json)
        return jsonify({"status": "created", "movie_id": movie_id}), 201
    except Exception as e:
        return error_response(e)


@movie_bp.route("/<int:movie_id>", methods=["PUT"])
def update_movie(movie_id):
    try:
        rows = service.update_movie(movie_id, request.json)
        if rows > 0:
            return jsonify({"status": "updated"}), 200
        else:
            return jsonify({"error": "Movie not found"}), 404
    except Exception as e:
        return error_response(e)


@movie_bp.route("/<int:movie_id>", methods=["DELETE"])
def delete_movie(movie_id):
    try:
        rows = service.delete_movie(movie_id)
        if rows > 0:
            return jsonify({"status": "deleted"}), 200
        else:
            return jsonify({"error": "Movie not found"}), 404
    except Exception as e:
        return error_response(e)


@movie_bp.route("/<int:movie_id>/actors", methods=["GET"])
def get_movie_actors(movie_id):
    """M:M - Вивести всіх акторів фільму"""
    try:
        actors = service.get_movie_actors(movie_id)
        if actors is None:
            return jsonify({"error": "Movie not found"}), 404
        return jsonify(actors), 200
    except Exception as e:
        return error_response(e)


@movie_bp.route("/<int:movie_id>/genres", methods=["GET"])
def get_movie_genres(movie_id):
    """M:M - Вивести всі жанри фільму"""
    try:
        genres = service.get_movie_genres(movie_id)
        if genres is None:
            return jsonify({"error": "Movie not found"}), 404
        return jsonify(genres), 200
    except Exception as e:
        return error_response(e)


@movie_bp.route("/<int:movie_id>/ratings", methods=["GET"])
def get_movie_ratings(movie_id):
    """M:1 - Вивести всі рейтинги фільму"""
    try:
        ratings = service.get_movie_ratings(movie_id)
        if ratings is None:
            return jsonify({"error": "Movie not found"}), 404
        return jsonify(ratings), 200
    except Exception as e:
        return error_response(e)


@movie_bp.route("/<int:movie_id>/reviews", methods=["GET"])
def get_movie_reviews(movie_id):
    """M:1 - Вивести всі відгуки фільму"""
    try:
        reviews = service.get_movie_reviews(movie_id)
        if reviews is None:
            return jsonify({"error": "Movie not found"}), 404
        return jsonify(reviews), 200
    except Exception as e:
        return error_response(e)
