from flask import Blueprint, jsonify, request

from routes.errors import error_response
from services.movie_actor_service import MovieActorService

movie_actor_bp = Blueprint("movie_actor_bp", __name__)
service = MovieActorService()


@movie_actor_bp.route("/", methods=["GET"])
def get_movie_actors():
    """M:M - Вивести всі зв'язки фільм-актор"""
    try:
        movie_actors = service.get_movie_actors()
        return jsonify(movie_actors), 200
    except Exception as e:
        return error_response(e)


@movie_actor_bp.route("/<int:movie_id>/<int:actor_id>", methods=["GET"])
def get_movie_actor(movie_id, actor_id):
    try:
        movie_actor = service.get_movie_actor(movie_id, actor_id)
        if movie_actor:
            return jsonify(movie_actor), 200
        else:
            return jsonify({"error": "MovieActor relation not found"}), 404
    except Exception as e:
        return error_response(e)


@movie_actor_bp.route("/", methods=["POST"])
def add_movie_actor():
    try:
        service.add_movie_actor(request.json)
        return jsonify({"status": "created"}), 201
    except Exception as e:
        return error_response(e)


@movie_actor_bp.route("/<int:movie_id>/<int:actor_id>", methods=["PUT"])
def update_movie_actor(movie_id, actor_id):
    try:
        rows = service.update_movie_actor(movie_id, actor_id, request.json)
        if rows > 0:
            return jsonify({"status": "updated"}), 200
        else:
            return jsonify({"error": "MovieActor relation not found"}), 404
    except Exception as e:
        return error_response(e)


@movie_actor_bp.route("/<int:movie_id>/<int:actor_id>", methods=["DELETE"])
def delete_movie_actor(movie_id, actor_id):
    try:
        rows = service.delete_movie_actor(movie_id, actor_id)
        if rows > 0:
            return jsonify({"status": "deleted"}), 200
        else:
            return jsonify({"error": "MovieActor relation not found"}), 404
    except Exception as e:
        return error_response(e)
