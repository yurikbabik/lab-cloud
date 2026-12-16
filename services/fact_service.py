from dao.fact_dao import FactDAO


class FactService:
    def __init__(self):
        self.dao = FactDAO()

    def get_facts(self):
        return self.dao.get_all()

    def get_fact_by_id(self, fact_id):
        return self.dao.get_by_id(fact_id)

    def add_fact(self, fact):
        return self.dao.create(fact)

    def update_fact(self, fact_id, fact):
        return self.dao.update(fact_id, fact)

    def delete_fact(self, fact_id):
        return self.dao.delete(fact_id)

    def get_facts_by_movie(self, movie_id):
        """М:1 - Вивести всі цікаві факти для фільму"""
        return self.dao.get_by_movie(movie_id)
