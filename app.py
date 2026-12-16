from datetime import date
from decimal import Decimal

from flask import Flask, jsonify, request
from flask.json.provider import DefaultJSONProvider

from routes.actor_routes import actor_bp
from routes.description_routes import description_bp
from routes.director_routes import director_bp
from routes.fact_routes import fact_bp
from routes.genre_routes import genre_bp
from routes.movie_actor_routes import movie_actor_bp
from routes.movie_genre_routes import movie_genre_bp
from routes.movie_routes import movie_bp
from routes.rating_routes import rating_bp
from routes.review_routes import review_bp
from routes.user_routes import user_bp


class JSONProvider(DefaultJSONProvider):
    """Дати як 1970-07-30 (їх можна відправити назад у PUT), кирилиця без \\uXXXX."""
    ensure_ascii = False

    @staticmethod
    def default(value):
        if isinstance(value, date):  # datetime - теж date
            return value.isoformat()
        if isinstance(value, Decimal):
            return float(value)
        return DefaultJSONProvider.default(value)


app = Flask(__name__)
app.json = JSONProvider(app)

# Основні таблиці
app.register_blueprint(movie_bp, url_prefix="/movies")
app.register_blueprint(director_bp, url_prefix="/directors")
app.register_blueprint(genre_bp, url_prefix="/genres")
app.register_blueprint(user_bp, url_prefix="/users")
app.register_blueprint(actor_bp, url_prefix="/actors")

# Додаткові таблиці
app.register_blueprint(rating_bp, url_prefix="/ratings")
app.register_blueprint(review_bp, url_prefix="/reviews")
app.register_blueprint(description_bp, url_prefix="/descriptions")
app.register_blueprint(fact_bp, url_prefix="/facts")

# Стикувальні таблиці (M:M)
app.register_blueprint(movie_actor_bp, url_prefix="/movie-actors")
app.register_blueprint(movie_genre_bp, url_prefix="/movie-genres")


@app.before_request
def require_json_object():
    if request.method in ("POST", "PUT") and not isinstance(request.get_json(silent=True), dict):
        return jsonify({"error": "Request body must be a JSON object"}), 400


@app.get("/")
def index():
    return jsonify({
        "service": "Netflix REST API",
        "endpoints": ["/health", "/movies/", "/directors/", "/genres/", "/actors/", "/users/",
                      "/ratings/", "/reviews/", "/descriptions/", "/facts/",
                      "/movie-actors/", "/movie-genres/"],
    })


@app.get("/health")
def health():
    """Чи живий сам процес. Базу навмисно не перевіряє: її збій не лікується рестартом застосунку."""
    return jsonify({"status": "ok"})


if __name__ == "__main__":
    # Лише для розробки. У контейнері застосунок запускає gunicorn.
    app.run(port=8080, debug=True)
