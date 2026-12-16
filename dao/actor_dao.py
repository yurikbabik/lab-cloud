from config.db_config import db_cursor


class ActorDAO:
    def get_all(self):
        with db_cursor(dictionary=True) as cursor:
            cursor.execute("SELECT * FROM Actors")
            data = cursor.fetchall()
        return data

    def get_by_id(self, actor_id):
        with db_cursor(dictionary=True) as cursor:
            cursor.execute("SELECT * FROM Actors WHERE actor_id = %s", (actor_id,))
            data = cursor.fetchone()
        return data

    def create(self, actor):
        with db_cursor() as cursor:
            cursor.execute(
                "INSERT INTO Actors (full_name, birth_date, nationality) VALUES (%s, %s, %s)",
                (actor["full_name"], actor.get("birth_date"), actor.get("nationality"))
            )
            actor_id = cursor.lastrowid
        return actor_id

    def update(self, actor_id, actor):
        with db_cursor() as cursor:
            cursor.execute(
                "UPDATE Actors SET full_name = %s, birth_date = %s, nationality = %s WHERE actor_id = %s",
                (actor["full_name"], actor.get("birth_date"), actor.get("nationality"), actor_id)
            )
            rows_affected = cursor.rowcount
        return rows_affected

    def delete(self, actor_id):
        with db_cursor() as cursor:
            cursor.execute("DELETE FROM Actors WHERE actor_id = %s", (actor_id,))
            rows_affected = cursor.rowcount
        return rows_affected

    def get_actor_movies(self, actor_id):
        """M:M - Вивести актора з вложеним масивом фільмів"""
        with db_cursor(dictionary=True) as cursor:
            cursor.execute("""
                SELECT a.actor_id, a.full_name, a.birth_date, a.nationality,
                       m.movie_id, m.title, m.release_year,
                       ma.role_name
                FROM Actors a
                LEFT JOIN MovieActors ma ON a.actor_id = ma.actor_id
                LEFT JOIN Movies m ON ma.movie_id = m.movie_id
                WHERE a.actor_id = %s
            """, (actor_id,))
            rows = cursor.fetchall()

        if not rows:
            return None

        # Формуємо структурований результат
        actor_data = {
            "actor_id": rows[0]["actor_id"],
            "full_name": rows[0]["full_name"],
            "birth_date": rows[0]["birth_date"],
            "nationality": rows[0]["nationality"],
            "movies": []
        }

        # Додаємо всі фільми у вложений масив
        for row in rows:
            if row["movie_id"]:  # Перевіряємо, чи є фільм
                movie = {
                    "movie_id": row["movie_id"],
                    "title": row["title"],
                    "release_year": row["release_year"],
                    "role_name": row["role_name"]
                }
                actor_data["movies"].append(movie)

        return actor_data
