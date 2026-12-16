from dao.movie_dao import MovieDAO


class MovieService:
    def __init__(self):
        self.dao = MovieDAO()

    def get_movies(self):
        return self.dao.get_all()

    def get_movie_by_id(self, movie_id):
        return self.dao.get_by_id(movie_id)

    def get_movies_by_year(self, year):
        return self.dao.get_by_year(year)

    def search_movies(self, title):
        return self.dao.search(title)

    def add_movie(self, movie):
        return self.dao.create(movie)

    def update_movie(self, movie_id, movie):
        return self.dao.update(movie_id, movie)

    def delete_movie(self, movie_id):
        return self.dao.delete(movie_id)

    def get_movie_actors(self, movie_id):
        return self.dao.get_movie_actors(movie_id)

    def get_movie_genres(self, movie_id):
        return self.dao.get_movie_genres(movie_id)

    def get_movie_ratings(self, movie_id):
        return self.dao.get_movie_ratings(movie_id)

    def get_movie_reviews(self, movie_id):
        return self.dao.get_movie_reviews(movie_id)
