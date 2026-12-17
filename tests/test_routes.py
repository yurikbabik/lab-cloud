import unittest
from datetime import date
from unittest.mock import patch

from mysql.connector import errorcode
from mysql.connector.errors import IntegrityError

from app import app
from config.db_config import DatabaseUnavailable


class TestRoutes(unittest.TestCase):
    """Тести маршрутів. Шар DAO підмінено, тому база для них не потрібна."""

    def setUp(self):
        self.client = app.test_client()

    def test_health(self):
        self.assertEqual(self.client.get("/health").json, {"status": "ok"})

    def test_get_movies(self):
        with patch("dao.movie_dao.MovieDAO.get_all", return_value=[{"movie_id": 1, "title": "Фільм"}]):
            response = self.client.get("/movies/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json[0]["title"], "Фільм")
        self.assertIn("Фільм", response.get_data(as_text=True))

    def test_filters_call_right_query(self):
        with patch("dao.movie_dao.MovieDAO.get_by_year", return_value=[]) as by_year:
            self.client.get("/movies/?year=2020")
        by_year.assert_called_once_with(2020)
        with patch("dao.movie_dao.MovieDAO.search", return_value=[]) as search:
            self.client.get("/movies/?title=Test")
        search.assert_called_once_with("Test")

    def test_reviews_limit_is_bounded(self):
        with patch("dao.review_dao.ReviewDAO.get_all", return_value=[]) as get_all:
            for query in ("", "?limit=20", "?limit=100000", "?limit=-5", "?limit=abc"):
                self.client.get(f"/reviews/{query}")
        self.assertEqual([call.args[0] for call in get_all.call_args_list], [50, 20, 100, 1, 50])

    def test_dates_are_iso(self):
        with patch("dao.actor_dao.ActorDAO.get_by_id", return_value={"birth_date": date(1974, 11, 11)}):
            self.assertEqual(self.client.get("/actors/1").json["birth_date"], "1974-11-11")

    def test_unknown_movie_is_404(self):
        with patch("dao.movie_dao.MovieDAO.get_by_id", return_value=None):
            self.assertEqual(self.client.get("/movies/999").status_code, 404)
        with patch("dao.movie_dao.MovieDAO.get_movie_actors", return_value=None):
            self.assertEqual(self.client.get("/movies/999/actors").status_code, 404)

    def test_bad_input_is_400(self):
        self.assertEqual(self.client.post("/movies/", data="not json").status_code, 400)
        self.assertEqual(self.client.post("/movies/", json=[1]).status_code, 400)

    def test_duplicate_is_409(self):
        error = IntegrityError(msg="duplicate", errno=errorcode.ER_DUP_ENTRY)
        with patch("dao.genre_dao.GenreDAO.create", side_effect=error):
            self.assertEqual(self.client.post("/genres/", json={"genre_name": "Drama"}).status_code, 409)

    def test_db_failure_is_503_without_details(self):
        with patch("dao.movie_dao.MovieDAO.get_all", side_effect=DatabaseUnavailable("secret-host")):
            response = self.client.get("/movies/")
        self.assertEqual(response.status_code, 503)
        self.assertNotIn("secret-host", response.get_data(as_text=True))


if __name__ == "__main__":
    unittest.main()
