from dao.description_dao import DescriptionDAO


class DescriptionService:
    def __init__(self):
        self.dao = DescriptionDAO()

    def get_descriptions(self):
        return self.dao.get_all()

    def get_description_by_id(self, description_id):
        return self.dao.get_by_id(description_id)

    def add_description(self, description):
        return self.dao.create(description)

    def update_description(self, description_id, description):
        return self.dao.update(description_id, description)

    def delete_description(self, description_id):
        return self.dao.delete(description_id)

    def get_description_by_movie(self, movie_id):
        """М:1 - Вивести опис для конкретного фільму"""
        return self.dao.get_by_movie(movie_id)
