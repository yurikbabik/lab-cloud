from flask import Blueprint, jsonify, request

from routes.errors import error_response
from services.fact_service import FactService

fact_bp = Blueprint("fact_bp", __name__)
service = FactService()


@fact_bp.route("/", methods=["GET"])
def get_facts():
    try:
        facts = service.get_facts()
        return jsonify(facts), 200
    except Exception as e:
        return error_response(e)


@fact_bp.route("/<int:fact_id>", methods=["GET"])
def get_fact(fact_id):
    try:
        fact = service.get_fact_by_id(fact_id)
        if fact:
            return jsonify(fact), 200
        else:
            return jsonify({"error": "Fact not found"}), 404
    except Exception as e:
        return error_response(e)


@fact_bp.route("/", methods=["POST"])
def add_fact():
    try:
        fact_id = service.add_fact(request.json)
        return jsonify({"status": "created", "fact_id": fact_id}), 201
    except Exception as e:
        return error_response(e)


@fact_bp.route("/<int:fact_id>", methods=["PUT"])
def update_fact(fact_id):
    try:
        rows = service.update_fact(fact_id, request.json)
        if rows > 0:
            return jsonify({"status": "updated"}), 200
        else:
            return jsonify({"error": "Fact not found"}), 404
    except Exception as e:
        return error_response(e)


@fact_bp.route("/<int:fact_id>", methods=["DELETE"])
def delete_fact(fact_id):
    try:
        rows = service.delete_fact(fact_id)
        if rows > 0:
            return jsonify({"status": "deleted"}), 200
        else:
            return jsonify({"error": "Fact not found"}), 404
    except Exception as e:
        return error_response(e)


@fact_bp.route("/movie/<int:movie_id>", methods=["GET"])
def get_facts_by_movie(movie_id):
    """М:1 - Вивести всі цікаві факти для фільму"""
    try:
        facts = service.get_facts_by_movie(movie_id)
        if facts:
            return jsonify(facts), 200
        else:
            return jsonify({"error": "No facts found for this movie"}), 404
    except Exception as e:
        return error_response(e)
