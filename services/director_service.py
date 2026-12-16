from dao.director_dao import DirectorDAO


class DirectorService:
    def __init__(self):
        self.dao = DirectorDAO()

    def get_directors(self):
        return self.dao.get_all()

    def get_director_by_id(self, director_id):
        return self.dao.get_by_id(director_id)

    def get_directors_by_country(self, country):
        return self.dao.get_by_country(country)

    def add_director(self, director):
        return self.dao.create(director)

    def update_director(self, director_id, director):
        return self.dao.update(director_id, director)

    def delete_director(self, director_id):
        return self.dao.delete(director_id)

    def get_director_movies(self, director_id):
        return self.dao.get_director_movies(director_id)
