from flask import Blueprint, jsonify, request

from routes.errors import error_response
from services.description_service import DescriptionService

description_bp = Blueprint("description_bp", __name__)
service = DescriptionService()


@description_bp.route("/", methods=["GET"])
def get_descriptions():
    try:
        descriptions = service.get_descriptions()
        return jsonify(descriptions), 200
    except Exception as e:
        return error_response(e)


@description_bp.route("/<int:description_id>", methods=["GET"])
def get_description(description_id):
    try:
        description = service.get_description_by_id(description_id)
        if description:
            return jsonify(description), 200
        else:
            return jsonify({"error": "Description not found"}), 404
    except Exception as e:
        return error_response(e)


@description_bp.route("/", methods=["POST"])
def add_description():
    try:
        description_id = service.add_description(request.json)
        return jsonify({"status": "created", "description_id": description_id}), 201
    except Exception as e:
        return error_response(e)


@description_bp.route("/<int:description_id>", methods=["PUT"])
def update_description(description_id):
    try:
        rows = service.update_description(description_id, request.json)
        if rows > 0:
            return jsonify({"status": "updated"}), 200
        else:
            return jsonify({"error": "Description not found"}), 404
    except Exception as e:
        return error_response(e)


@description_bp.route("/<int:description_id>", methods=["DELETE"])
def delete_description(description_id):
    try:
        rows = service.delete_description(description_id)
        if rows > 0:
            return jsonify({"status": "deleted"}), 200
        else:
            return jsonify({"error": "Description not found"}), 404
    except Exception as e:
        return error_response(e)


@description_bp.route("/movie/<int:movie_id>", methods=["GET"])
def get_description_by_movie(movie_id):
    """М:1 - Вивести опис конкретного фільму"""
    try:
        description = service.get_description_by_movie(movie_id)
        if description:
            return jsonify(description), 200
        else:
            return jsonify({"error": "Description not found for this movie"}), 404
    except Exception as e:
        return error_response(e)
