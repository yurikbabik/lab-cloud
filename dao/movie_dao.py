from config.db_config import db_cursor


class MovieDAO:
    def get_all(self):
        with db_cursor(dictionary=True) as cursor:
            cursor.execute("SELECT * FROM Movies")
            data = cursor.fetchall()
        return data

    def get_by_id(self, movie_id):
        with db_cursor(dictionary=True) as cursor:
            cursor.execute("SELECT * FROM Movies WHERE movie_id = %s", (movie_id,))
            data = cursor.fetchone()
        return data

    def get_by_year(self, year):
        with db_cursor(dictionary=True) as cursor:
            cursor.execute("SELECT * FROM Movies WHERE release_year = %s", (year,))
            data = cursor.fetchall()
        return data

    def search(self, title):
        with db_cursor(dictionary=True) as cursor:
            cursor.execute("SELECT * FROM Movies WHERE title LIKE %s", (f"%{title}%",))
            data = cursor.fetchall()
        return data

    def create(self, movie):
        with db_cursor() as cursor:
            cursor.execute(
                "INSERT INTO Movies (title, release_year, director_id, duration_minutes, country) VALUES (%s,%s,%s,%s,%s)",
                (movie["title"], movie["release_year"], movie.get("director_id"), movie.get("duration_minutes"), movie.get("country"))
            )
            movie_id = cursor.lastrowid
        return movie_id

    def update(self, movie_id, movie):
        with db_cursor() as cursor:
            cursor.execute(
                "UPDATE Movies SET title = %s, release_year = %s, director_id = %s, duration_minutes = %s, country = %s WHERE movie_id = %s",
                (movie["title"], movie["release_year"], movie.get("director_id"), movie.get("duration_minutes"), movie.get("country"), movie_id)
            )
            rows_affected = cursor.rowcount
        return rows_affected

    def delete(self, movie_id):
        with db_cursor() as cursor:
            cursor.execute("DELETE FROM Movies WHERE movie_id = %s", (movie_id,))
            rows_affected = cursor.rowcount
        return rows_affected

    def get_movie_actors(self, movie_id):
        """M:M - Вивести фільм з вложеним масивом акторів"""
        with db_cursor(dictionary=True) as cursor:
            cursor.execute("""
                SELECT m.movie_id, m.title, m.release_year,
                       a.actor_id, a.full_name, a.birth_date, a.nationality,
                       ma.role_name
                FROM Movies m
                LEFT JOIN MovieActors ma ON m.movie_id = ma.movie_id
                LEFT JOIN Actors a ON ma.actor_id = a.actor_id
                WHERE m.movie_id = %s
            """, (movie_id,))
            rows = cursor.fetchall()

        if not rows:
            return None

        # Формуємо структурований результат
        movie_data = {
            "movie_id": rows[0]["movie_id"],
            "title": rows[0]["title"],
            "release_year": rows[0]["release_year"],
            "actors": []
        }

        # Додаємо всіх акторів у вложений масив
        for row in rows:
            if row["actor_id"]:  # Перевіряємо, чи є актор
                actor = {
                    "actor_id": row["actor_id"],
                    "full_name": row["full_name"],
                    "birth_date": row["birth_date"],
                    "nationality": row["nationality"],
                    "role_name": row["role_name"]
                }
                movie_data["actors"].append(actor)

        return movie_data

    def get_movie_genres(self, movie_id):
        """M:M - Вивести фільм з вложеним масивом жанрів"""
        with db_cursor(dictionary=True) as cursor:
            cursor.execute("""
                SELECT m.movie_id, m.title, m.release_year,
                       g.genre_id, g.genre_name
                FROM Movies m
                LEFT JOIN MovieGenres mg ON m.movie_id = mg.movie_id
                LEFT JOIN Genres g ON mg.genre_id = g.genre_id
                WHERE m.movie_id = %s
            """, (movie_id,))
            rows = cursor.fetchall()

        if not rows:
            return None

        # Формуємо структурований результат
        movie_data = {
            "movie_id": rows[0]["movie_id"],
            "title": rows[0]["title"],
            "release_year": rows[0]["release_year"],
            "genres": []
        }

        # Додаємо всі жанри у вложений масив
        for row in rows:
            if row["genre_id"]:  # Перевіряємо, чи є жанр
                genre = {
                    "genre_id": row["genre_id"],
                    "genre_name": row["genre_name"]
                }
                movie_data["genres"].append(genre)

        return movie_data

    def get_movie_ratings(self, movie_id):
        """M:1 - Вивести фільм з вложеним масивом рейтингів"""
        with db_cursor(dictionary=True) as cursor:
            cursor.execute("""
                SELECT m.movie_id, m.title, m.release_year,
                       r.rating_id, r.rating_value, r.rating_date,
                       u.user_id, u.username
                FROM Movies m
                LEFT JOIN Ratings r ON m.movie_id = r.movie_id
                LEFT JOIN Users u ON r.user_id = u.user_id
                WHERE m.movie_id = %s
                ORDER BY r.rating_date DESC
            """, (movie_id,))
            rows = cursor.fetchall()

        if not rows:
            return None

        # Формуємо структурований результат
        movie_data = {
            "movie_id": rows[0]["movie_id"],
            "title": rows[0]["title"],
            "release_year": rows[0]["release_year"],
            "ratings": []
        }

        # Додаємо всі рейтинги у вложений масив
        for row in rows:
            if row["rating_id"]:  # Перевіряємо, чи є рейтинг
                rating = {
                    "rating_id": row["rating_id"],
                    "rating_value": row["rating_value"],
                    "rating_date": row["rating_date"],
                    "user_id": row["user_id"],
                    "username": row["username"]
                }
                movie_data["ratings"].append(rating)

        return movie_data

    def get_movie_reviews(self, movie_id):
        """M:1 - Вивести фільм з вложеним масивом відгуків"""
        with db_cursor(dictionary=True) as cursor:
            cursor.execute("""
                SELECT m.movie_id, m.title, m.release_year,
                       r.review_id, r.review_text, r.review_date,
                       u.user_id, u.username
                FROM Movies m
                LEFT JOIN Reviews r ON m.movie_id = r.movie_id
                LEFT JOIN Users u ON r.user_id = u.user_id
                WHERE m.movie_id = %s
                ORDER BY r.review_date DESC
            """, (movie_id,))
            rows = cursor.fetchall()

        if not rows:
            return None

        # Формуємо структурований результат
        movie_data = {
            "movie_id": rows[0]["movie_id"],
            "title": rows[0]["title"],
            "release_year": rows[0]["release_year"],
            "reviews": []
        }

        # Додаємо всі відгуки у вложений масив
        for row in rows:
            if row["review_id"]:  # Перевіряємо, чи є відгук
                review = {
                    "review_id": row["review_id"],
                    "review_text": row["review_text"],
                    "review_date": row["review_date"],
                    "user_id": row["user_id"],
                    "username": row["username"]
                }
                movie_data["reviews"].append(review)

        return movie_data
