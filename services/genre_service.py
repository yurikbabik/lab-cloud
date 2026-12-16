from dao.genre_dao import GenreDAO


class GenreService:
    def __init__(self):
        self.dao = GenreDAO()

    def get_genres(self):
        return self.dao.get_all()

    def get_genre_by_id(self, genre_id):
        return self.dao.get_by_id(genre_id)

    def add_genre(self, genre):
        return self.dao.create(genre)

    def update_genre(self, genre_id, genre):
        return self.dao.update(genre_id, genre)

    def delete_genre(self, genre_id):
        return self.dao.delete(genre_id)

    def get_genre_movies(self, genre_id):
        return self.dao.get_genre_movies(genre_id)
