from flask import Blueprint, jsonify, request

from routes.errors import error_response
from services.actor_service import ActorService

actor_bp = Blueprint("actor_bp", __name__)
service = ActorService()


@actor_bp.route("/", methods=["GET"])
def get_actors():
    try:
        actors = service.get_actors()
        return jsonify(actors), 200
    except Exception as e:
        return error_response(e)


@actor_bp.route("/<int:actor_id>", methods=["GET"])
def get_actor(actor_id):
    try:
        actor = service.get_actor_by_id(actor_id)
        if actor:
            return jsonify(actor), 200
        else:
            return jsonify({"error": "Actor not found"}), 404
    except Exception as e:
        return error_response(e)


@actor_bp.route("/", methods=["POST"])
def add_actor():
    try:
        actor_id = service.add_actor(request.json)
        return jsonify({"status": "created", "actor_id": actor_id}), 201
    except Exception as e:
        return error_response(e)


@actor_bp.route("/<int:actor_id>", methods=["PUT"])
def update_actor(actor_id):
    try:
        rows = service.update_actor(actor_id, request.json)
        if rows > 0:
            return jsonify({"status": "updated"}), 200
        else:
            return jsonify({"error": "Actor not found"}), 404
    except Exception as e:
        return error_response(e)


@actor_bp.route("/<int:actor_id>", methods=["DELETE"])
def delete_actor(actor_id):
    try:
        rows = service.delete_actor(actor_id)
        if rows > 0:
            return jsonify({"status": "deleted"}), 200
        else:
            return jsonify({"error": "Actor not found"}), 404
    except Exception as e:
        return error_response(e)


@actor_bp.route("/<int:actor_id>/movies", methods=["GET"])
def get_actor_movies(actor_id):
    """M:M - Вивести всі фільми, в яких грав актор"""
    try:
        movies = service.get_actor_movies(actor_id)
        if movies is None:
            return jsonify({"error": "Actor not found"}), 404
        return jsonify(movies), 200
    except Exception as e:
        return error_response(e)
