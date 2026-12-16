from dao.rating_dao import RatingDAO


class RatingService:
    def __init__(self):
        self.dao = RatingDAO()

    def get_ratings(self):
        return self.dao.get_all()

    def get_rating_by_id(self, rating_id):
        return self.dao.get_by_id(rating_id)

    def add_rating(self, rating):
        return self.dao.create(rating)

    def update_rating(self, rating_id, rating):
        return self.dao.update(rating_id, rating)

    def delete_rating(self, rating_id):
        return self.dao.delete(rating_id)

    def get_ratings_by_movie(self, movie_id):
        """М:1 - Вивести всі рейтинги для конкретного фільму"""
        return self.dao.get_by_movie(movie_id)

    def get_ratings_by_user(self, user_id):
        """М:1 - Вивести всі рейтинги користувача"""
        return self.dao.get_by_user(user_id)
