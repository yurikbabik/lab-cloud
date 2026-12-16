from config.db_config import db_cursor


class MovieActorDAO:
    def get_all(self):
        """Вивести всі зв'язки фільм-актор"""
        with db_cursor(dictionary=True) as cursor:
            cursor.execute("""
                SELECT ma.*, m.title, a.full_name
                FROM MovieActors ma
                LEFT JOIN Movies m ON ma.movie_id = m.movie_id
                LEFT JOIN Actors a ON ma.actor_id = a.actor_id
            """)
            data = cursor.fetchall()
        return data

    def get_by_ids(self, movie_id, actor_id):
        with db_cursor(dictionary=True) as cursor:
            cursor.execute("""
                SELECT ma.*, m.title, a.full_name
                FROM MovieActors ma
                LEFT JOIN Movies m ON ma.movie_id = m.movie_id
                LEFT JOIN Actors a ON ma.actor_id = a.actor_id
                WHERE ma.movie_id = %s AND ma.actor_id = %s
            """, (movie_id, actor_id))
            data = cursor.fetchone()
        return data

    def create(self, movie_actor):
        with db_cursor() as cursor:
            cursor.execute(
                "INSERT INTO MovieActors (movie_id, actor_id, role_name) VALUES (%s, %s, %s)",
                (movie_actor["movie_id"], movie_actor["actor_id"], movie_actor.get("role_name"))
            )
        return True

    def update(self, movie_id, actor_id, movie_actor):
        with db_cursor() as cursor:
            cursor.execute(
                "UPDATE MovieActors SET role_name = %s WHERE movie_id = %s AND actor_id = %s",
                (movie_actor.get("role_name"), movie_id, actor_id)
            )
            rows_affected = cursor.rowcount
        return rows_affected

    def delete(self, movie_id, actor_id):
        with db_cursor() as cursor:
            cursor.execute("DELETE FROM MovieActors WHERE movie_id = %s AND actor_id = %s", (movie_id, actor_id))
            rows_affected = cursor.rowcount
        return rows_affected
