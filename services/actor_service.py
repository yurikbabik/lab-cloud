from dao.actor_dao import ActorDAO


class ActorService:
    def __init__(self):
        self.dao = ActorDAO()

    def get_actors(self):
        return self.dao.get_all()

    def get_actor_by_id(self, actor_id):
        return self.dao.get_by_id(actor_id)

    def add_actor(self, actor):
        return self.dao.create(actor)

    def update_actor(self, actor_id, actor):
        return self.dao.update(actor_id, actor)

    def delete_actor(self, actor_id):
        return self.dao.delete(actor_id)

    def get_actor_movies(self, actor_id):
        return self.dao.get_actor_movies(actor_id)
