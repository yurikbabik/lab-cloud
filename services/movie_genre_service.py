from dao.movie_genre_dao import MovieGenreDAO


class MovieGenreService:
    def __init__(self):
        self.dao = MovieGenreDAO()

    def get_movie_genres(self):
        return self.dao.get_all()

    def get_movie_genre(self, movie_id, genre_id):
        return self.dao.get_by_ids(movie_id, genre_id)

    def add_movie_genre(self, movie_genre):
        return self.dao.create(movie_genre)

    def update_movie_genre(self, movie_id, genre_id, movie_genre):
        return self.dao.update(movie_id, genre_id, movie_genre)

    def delete_movie_genre(self, movie_id, genre_id):
        return self.dao.delete(movie_id, genre_id)
