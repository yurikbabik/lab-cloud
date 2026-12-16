from flask import Blueprint, jsonify, request

from routes.errors import error_response
from services.rating_service import RatingService

rating_bp = Blueprint("rating_bp", __name__)
service = RatingService()


@rating_bp.route("/", methods=["GET"])
def get_ratings():
    try:
        ratings = service.get_ratings()
        return jsonify(ratings), 200
    except Exception as e:
        return error_response(e)


@rating_bp.route("/<int:rating_id>", methods=["GET"])
def get_rating(rating_id):
    try:
        rating = service.get_rating_by_id(rating_id)
        if rating:
            return jsonify(rating), 200
        else:
            return jsonify({"error": "Rating not found"}), 404
    except Exception as e:
        return error_response(e)


@rating_bp.route("/", methods=["POST"])
def add_rating():
    try:
        rating_id = service.add_rating(request.json)
        return jsonify({"status": "created", "rating_id": rating_id}), 201
    except Exception as e:
        return error_response(e)


@rating_bp.route("/<int:rating_id>", methods=["PUT"])
def update_rating(rating_id):
    try:
        rows = service.update_rating(rating_id, request.json)
        if rows > 0:
            return jsonify({"status": "updated"}), 200
        else:
            return jsonify({"error": "Rating not found"}), 404
    except Exception as e:
        return error_response(e)


@rating_bp.route("/<int:rating_id>", methods=["DELETE"])
def delete_rating(rating_id):
    try:
        rows = service.delete_rating(rating_id)
        if rows > 0:
            return jsonify({"status": "deleted"}), 200
        else:
            return jsonify({"error": "Rating not found"}), 404
    except Exception as e:
        return error_response(e)


@rating_bp.route("/movie/<int:movie_id>", methods=["GET"])
def get_ratings_by_movie(movie_id):
    """М:1 - Вивести всі рейтинги для конкретного фільму"""
    try:
        ratings = service.get_ratings_by_movie(movie_id)
        if ratings:
            return jsonify(ratings), 200
        else:
            return jsonify({"error": "No ratings found for this movie"}), 404
    except Exception as e:
        return error_response(e)


@rating_bp.route("/user/<int:user_id>", methods=["GET"])
def get_ratings_by_user(user_id):
    """М:1 - Вивести всі рейтинги користувача"""
    try:
        ratings = service.get_ratings_by_user(user_id)
        if ratings:
            return jsonify(ratings), 200
        else:
            return jsonify({"error": "No ratings found for this user"}), 404
    except Exception as e:
        return error_response(e)
