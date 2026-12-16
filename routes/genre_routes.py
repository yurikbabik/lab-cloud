from flask import Blueprint, jsonify, request

from routes.errors import error_response
from services.genre_service import GenreService

genre_bp = Blueprint("genre_bp", __name__)
service = GenreService()


@genre_bp.route("/", methods=["GET"])
def get_genres():
    try:
        genres = service.get_genres()
        return jsonify(genres), 200
    except Exception as e:
        return error_response(e)


@genre_bp.route("/<int:genre_id>", methods=["GET"])
def get_genre(genre_id):
    try:
        genre = service.get_genre_by_id(genre_id)
        if genre:
            return jsonify(genre), 200
        else:
            return jsonify({"error": "Genre not found"}), 404
    except Exception as e:
        return error_response(e)


@genre_bp.route("/", methods=["POST"])
def add_genre():
    try:
        genre_id = service.add_genre(request.json)
        return jsonify({"status": "created", "genre_id": genre_id}), 201
    except Exception as e:
        return error_response(e)


@genre_bp.route("/<int:genre_id>", methods=["PUT"])
def update_genre(genre_id):
    try:
        rows = service.update_genre(genre_id, request.json)
        if rows > 0:
            return jsonify({"status": "updated"}), 200
        else:
            return jsonify({"error": "Genre not found"}), 404
    except Exception as e:
        return error_response(e)


@genre_bp.route("/<int:genre_id>", methods=["DELETE"])
def delete_genre(genre_id):
    try:
        rows = service.delete_genre(genre_id)
        if rows > 0:
            return jsonify({"status": "deleted"}), 200
        else:
            return jsonify({"error": "Genre not found"}), 404
    except Exception as e:
        return error_response(e)


@genre_bp.route("/<int:genre_id>/movies", methods=["GET"])
def get_genre_movies(genre_id):
    """M:M - Вивести всі фільми жанру"""
    try:
        movies = service.get_genre_movies(genre_id)
        if movies is None:
            return jsonify({"error": "Genre not found"}), 404
        return jsonify(movies), 200
    except Exception as e:
        return error_response(e)
