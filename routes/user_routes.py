from flask import Blueprint, jsonify, request

from routes.errors import error_response
from services.user_service import UserService

user_bp = Blueprint("user_bp", __name__)
service = UserService()


@user_bp.route("/", methods=["GET"])
def get_users():
    try:
        users = service.get_users()
        return jsonify(users), 200
    except Exception as e:
        return error_response(e)


@user_bp.route("/<int:user_id>", methods=["GET"])
def get_user(user_id):
    try:
        user = service.get_user_by_id(user_id)
        if user:
            return jsonify(user), 200
        else:
            return jsonify({"error": "User not found"}), 404
    except Exception as e:
        return error_response(e)


@user_bp.route("/", methods=["POST"])
def add_user():
    try:
        user_id = service.add_user(request.json)
        return jsonify({"status": "created", "user_id": user_id}), 201
    except Exception as e:
        return error_response(e)


@user_bp.route("/<int:user_id>", methods=["PUT"])
def update_user(user_id):
    try:
        rows = service.update_user(user_id, request.json)
        if rows > 0:
            return jsonify({"status": "updated"}), 200
        else:
            return jsonify({"error": "User not found"}), 404
    except Exception as e:
        return error_response(e)


@user_bp.route("/<int:user_id>", methods=["DELETE"])
def delete_user(user_id):
    try:
        rows = service.delete_user(user_id)
        if rows > 0:
            return jsonify({"status": "deleted"}), 200
        else:
            return jsonify({"error": "User not found"}), 404
    except Exception as e:
        return error_response(e)


@user_bp.route("/<int:user_id>/ratings", methods=["GET"])
def get_user_ratings(user_id):
    """M:1 - Вивести всі рейтинги конкретного користувача"""
    try:
        ratings = service.get_user_ratings(user_id)
        if ratings is None:
            return jsonify({"error": "User not found"}), 404
        return jsonify(ratings), 200
    except Exception as e:
        return error_response(e)


@user_bp.route("/<int:user_id>/reviews", methods=["GET"])
def get_user_reviews(user_id):
    """M:1 - Вивести всі відгуки конкретного користувача"""
    try:
        reviews = service.get_user_reviews(user_id)
        if reviews is None:
            return jsonify({"error": "User not found"}), 404
        return jsonify(reviews), 200
    except Exception as e:
        return error_response(e)
