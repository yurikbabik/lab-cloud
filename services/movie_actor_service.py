from dao.movie_actor_dao import MovieActorDAO


class MovieActorService:
    def __init__(self):
        self.dao = MovieActorDAO()

    def get_movie_actors(self):
        return self.dao.get_all()

    def get_movie_actor(self, movie_id, actor_id):
        return self.dao.get_by_ids(movie_id, actor_id)

    def add_movie_actor(self, movie_actor):
        return self.dao.create(movie_actor)

    def update_movie_actor(self, movie_id, actor_id, movie_actor):
        return self.dao.update(movie_id, actor_id, movie_actor)

    def delete_movie_actor(self, movie_id, actor_id):
        return self.dao.delete(movie_id, actor_id)
