from flask import Blueprint, jsonify, request

from routes.errors import error_response
from services.review_service import ReviewService

review_bp = Blueprint("review_bp", __name__)
service = ReviewService()


@review_bp.route("/", methods=["GET"])
def get_reviews():
    try:
        reviews = service.get_reviews(request.args.get("limit", 50, type=int))
        return jsonify(reviews), 200
    except Exception as e:
        return error_response(e)


@review_bp.route("/<int:review_id>", methods=["GET"])
def get_review(review_id):
    try:
        review = service.get_review_by_id(review_id)
        if review:
            return jsonify(review), 200
        else:
            return jsonify({"error": "Review not found"}), 404
    except Exception as e:
        return error_response(e)


@review_bp.route("/", methods=["POST"])
def add_review():
    try:
        review_id = service.add_review(request.json)
        return jsonify({"status": "created", "review_id": review_id}), 201
    except Exception as e:
        return error_response(e)


@review_bp.route("/<int:review_id>", methods=["PUT"])
def update_review(review_id):
    try:
        rows = service.update_review(review_id, request.json)
        if rows > 0:
            return jsonify({"status": "updated"}), 200
        else:
            return jsonify({"error": "Review not found"}), 404
    except Exception as e:
        return error_response(e)


@review_bp.route("/<int:review_id>", methods=["DELETE"])
def delete_review(review_id):
    try:
        rows = service.delete_review(review_id)
        if rows > 0:
            return jsonify({"status": "deleted"}), 200
        else:
            return jsonify({"error": "Review not found"}), 404
    except Exception as e:
        return error_response(e)


@review_bp.route("/movie/<int:movie_id>", methods=["GET"])
def get_reviews_by_movie(movie_id):
    """М:1 - Вивести всі відгуки для конкретного фільму"""
    try:
        reviews = service.get_reviews_by_movie(movie_id)
        if reviews:
            return jsonify(reviews), 200
        else:
            return jsonify({"error": "No reviews found for this movie"}), 404
    except Exception as e:
        return error_response(e)


@review_bp.route("/user/<int:user_id>", methods=["GET"])
def get_reviews_by_user(user_id):
    """М:1 - Вивести всі відгуки користувача"""
    try:
        reviews = service.get_reviews_by_user(user_id)
        if reviews:
            return jsonify(reviews), 200
        else:
            return jsonify({"error": "No reviews found for this user"}), 404
    except Exception as e:
        return error_response(e)
