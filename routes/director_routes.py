from flask import Blueprint, jsonify, request

from routes.errors import error_response
from services.director_service import DirectorService

director_bp = Blueprint("director_bp", __name__)
service = DirectorService()


@director_bp.route("/", methods=["GET"])
def get_directors():
    try:
        country = request.args.get("country")
        
        if country:
            directors = service.get_directors_by_country(country)
        else:
            directors = service.get_directors()
        
        return jsonify(directors), 200
    except Exception as e:
        return error_response(e)


@director_bp.route("/<int:director_id>", methods=["GET"])
def get_director(director_id):
    try:
        director = service.get_director_by_id(director_id)
        if director:
            return jsonify(director), 200
        else:
            return jsonify({"error": "Director not found"}), 404
    except Exception as e:
        return error_response(e)


@director_bp.route("/", methods=["POST"])
def add_director():
    try:
        director_id = service.add_director(request.json)
        return jsonify({"status": "created", "director_id": director_id}), 201
    except Exception as e:
        return error_response(e)


@director_bp.route("/<int:director_id>", methods=["PUT"])
def update_director(director_id):
    try:
        rows = service.update_director(director_id, request.json)
        if rows > 0:
            return jsonify({"status": "updated"}), 200
        else:
            return jsonify({"error": "Director not found"}), 404
    except Exception as e:
        return error_response(e)


@director_bp.route("/<int:director_id>", methods=["DELETE"])
def delete_director(director_id):
    try:
        rows = service.delete_director(director_id)
        if rows > 0:
            return jsonify({"status": "deleted"}), 200
        else:
            return jsonify({"error": "Director not found"}), 404
    except Exception as e:
        return error_response(e)


@director_bp.route("/<int:director_id>/movies", methods=["GET"])
def get_director_movies(director_id):
    """M:1 - Вивести всі фільми режисера"""
    try:
        movies = service.get_director_movies(director_id)
        if movies is None:
            return jsonify({"error": "Director not found"}), 404
        return jsonify(movies), 200
    except Exception as e:
        return error_response(e)
