from dao.user_dao import UserDAO


class UserService:
    def __init__(self):
        self.dao = UserDAO()

    def get_users(self):
        return self.dao.get_all()

    def get_user_by_id(self, user_id):
        return self.dao.get_by_id(user_id)

    def add_user(self, user):
        return self.dao.create(user)

    def update_user(self, user_id, user):
        return self.dao.update(user_id, user)

    def delete_user(self, user_id):
        return self.dao.delete(user_id)

    def get_user_ratings(self, user_id):
        return self.dao.get_user_ratings(user_id)

    def get_user_reviews(self, user_id):
        return self.dao.get_user_reviews(user_id)
