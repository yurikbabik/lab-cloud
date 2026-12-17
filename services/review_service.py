from dao.review_dao import ReviewDAO


class ReviewService:
    def __init__(self):
        self.dao = ReviewDAO()

    def get_reviews(self, limit=50):
        return self.dao.get_all(max(1, min(limit, 100)))

    def get_review_by_id(self, review_id):
        return self.dao.get_by_id(review_id)

    def add_review(self, review):
        return self.dao.create(review)

    def update_review(self, review_id, review):
        return self.dao.update(review_id, review)

    def delete_review(self, review_id):
        return self.dao.delete(review_id)

    def get_reviews_by_movie(self, movie_id):
        """М:1 - Вивести всі відгуки для конкретного фільму"""
        return self.dao.get_by_movie(movie_id)

    def get_reviews_by_user(self, user_id):
        """М:1 - Вивести всі відгуки користувача"""
        return self.dao.get_by_user(user_id)
