import unittest
from unittest.mock import Mock
from services.movie_service import MovieService
from services.director_service import DirectorService
from services.genre_service import GenreService
from services.actor_service import ActorService


class TestMovieService(unittest.TestCase):
    """Тести для MovieService"""
    
    def setUp(self):
        """Ініціалізація сервісу перед кожним тестом"""
        self.service = MovieService()
    
    def test_get_movies(self):
        """Тест отримання всіх фільмів"""
        # Mock DAO
        self.service.dao.get_all = Mock(return_value=[
            {"id": 1, "title": "Movie1", "year": 2020},
            {"id": 2, "title": "Movie2", "year": 2021}
        ])
        
        movies = self.service.get_movies()
        self.assertEqual(len(movies), 2)
        self.assertEqual(movies[0]["title"], "Movie1")
    
    def test_get_movie_by_id(self):
        """Тест отримання фільму за ID"""
        self.service.dao.get_by_id = Mock(return_value={"id": 1, "title": "Test Movie"})
        
        movie = self.service.get_movie_by_id(1)
        self.assertIsNotNone(movie)
        self.assertEqual(movie["title"], "Test Movie")
    
    def test_get_movies_by_year(self):
        """Тест отримання фільмів за роком"""
        self.service.dao.get_by_year = Mock(return_value=[
            {"id": 1, "title": "Movie1", "year": 2020}
        ])
        
        movies = self.service.get_movies_by_year(2020)
        self.assertEqual(len(movies), 1)
        self.assertEqual(movies[0]["year"], 2020)
    
    def test_search_movies(self):
        """Тест пошуку фільмів за назвою"""
        self.service.dao.search = Mock(return_value=[
            {"id": 1, "title": "Test Movie"}
        ])
        
        movies = self.service.search_movies("Test")
        self.assertEqual(len(movies), 1)
        self.assertIn("Test", movies[0]["title"])
    
    def test_add_movie(self):
        """Тест додавання нового фільму"""
        movie_data = {"title": "New Movie", "year": 2023}
        self.service.dao.create = Mock(return_value={"id": 3, **movie_data})
        
        result = self.service.add_movie(movie_data)
        self.assertEqual(result["title"], "New Movie")
        self.service.dao.create.assert_called_once()
    
    def test_update_movie(self):
        """Тест оновлення фільму"""
        update_data = {"title": "Updated Movie"}
        self.service.dao.update = Mock(return_value=True)
        
        result = self.service.update_movie(1, update_data)
        self.assertTrue(result)
        self.service.dao.update.assert_called_once()
    
    def test_delete_movie(self):
        """Тест видалення фільму"""
        self.service.dao.delete = Mock(return_value=True)
        
        result = self.service.delete_movie(1)
        self.assertTrue(result)
        self.service.dao.delete.assert_called_once()


class TestDirectorService(unittest.TestCase):
    """Тести для DirectorService"""
    
    def setUp(self):
        """Ініціалізація сервісу"""
        self.service = DirectorService()
    
    def test_get_directors(self):
        """Тест отримання всіх режисерів"""
        self.service.dao.get_all = Mock(return_value=[
            {"id": 1, "name": "Director1"}
        ])
        
        directors = self.service.get_directors()
        self.assertEqual(len(directors), 1)


class TestGenreService(unittest.TestCase):
    """Тести для GenreService"""
    
    def setUp(self):
        """Ініціалізація сервісу"""
        self.service = GenreService()
    
    def test_get_genres(self):
        """Тест отримання всіх жанрів"""
        self.service.dao.get_all = Mock(return_value=[
            {"id": 1, "name": "Action"}
        ])
        
        genres = self.service.get_genres()
        self.assertEqual(len(genres), 1)


class TestActorService(unittest.TestCase):
    """Тести для ActorService"""
    
    def setUp(self):
        """Ініціалізація сервісу"""
        self.service = ActorService()
    
    def test_get_actors(self):
        """Тест отримання всіх акторів"""
        self.service.dao.get_all = Mock(return_value=[
            {"id": 1, "name": "Actor1"}
        ])
        
        actors = self.service.get_actors()
        self.assertEqual(len(actors), 1)


if __name__ == "__main__":
    unittest.main()
