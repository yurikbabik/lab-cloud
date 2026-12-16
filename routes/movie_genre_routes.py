from flask import Blueprint, jsonify, request

from routes.errors import error_response
from services.movie_genre_service import MovieGenreService

movie_genre_bp = Blueprint("movie_genre_bp", __name__)
service = MovieGenreService()


@movie_genre_bp.route("/", methods=["GET"])
def get_movie_genres():
    """M:M - Вивести всі зв'язки фільм-жанр"""
    try:
        movie_genres = service.get_movie_genres()
        return jsonify(movie_genres), 200
    except Exception as e:
        return error_response(e)


@movie_genre_bp.route("/<int:movie_id>/<int:genre_id>", methods=["GET"])
def get_movie_genre(movie_id, genre_id):
    try:
        movie_genre = service.get_movie_genre(movie_id, genre_id)
        if movie_genre:
            return jsonify(movie_genre), 200
        else:
            return jsonify({"error": "MovieGenre relation not found"}), 404
    except Exception as e:
        return error_response(e)


@movie_genre_bp.route("/", methods=["POST"])
def add_movie_genre():
    try:
        service.add_movie_genre(request.json)
        return jsonify({"status": "created"}), 201
    except Exception as e:
        return error_response(e)


@movie_genre_bp.route("/<int:movie_id>/<int:genre_id>", methods=["PUT"])
def update_movie_genre(movie_id, genre_id):
    """Оновити жанр фільму"""
    try:
        rows = service.update_movie_genre(movie_id, genre_id, request.json)
        if rows > 0:
            return jsonify({"status": "updated"}), 200
        else:
            return jsonify({"error": "MovieGenre relation not found"}), 404
    except Exception as e:
        return error_response(e)


@movie_genre_bp.route("/<int:movie_id>/<int:genre_id>", methods=["DELETE"])
def delete_movie_genre(movie_id, genre_id):
    try:
        rows = service.delete_movie_genre(movie_id, genre_id)
        if rows > 0:
            return jsonify({"status": "deleted"}), 200
        else:
            return jsonify({"error": "MovieGenre relation not found"}), 404
    except Exception as e:
        return error_response(e)
