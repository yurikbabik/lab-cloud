from config.db_config import db_cursor


class RatingDAO:
    def get_all(self):
        with db_cursor(dictionary=True) as cursor:
            cursor.execute("""
                SELECT r.*, m.title, u.username 
                FROM Ratings r
                LEFT JOIN Movies m ON r.movie_id = m.movie_id
                LEFT JOIN Users u ON r.user_id = u.user_id
            """)
            data = cursor.fetchall()
        return data

    def get_by_id(self, rating_id):
        with db_cursor(dictionary=True) as cursor:
            cursor.execute("""
                SELECT r.*, m.title, u.username 
                FROM Ratings r
                LEFT JOIN Movies m ON r.movie_id = m.movie_id
                LEFT JOIN Users u ON r.user_id = u.user_id
                WHERE r.rating_id = %s
            """, (rating_id,))
            data = cursor.fetchone()
        return data

    def create(self, rating):
        with db_cursor() as cursor:
            cursor.execute(
                "INSERT INTO Ratings (movie_id, user_id, rating_value) VALUES (%s, %s, %s)",
                (rating["movie_id"], rating["user_id"], rating["rating_value"])
            )
            rating_id = cursor.lastrowid
        return rating_id

    def update(self, rating_id, rating):
        with db_cursor() as cursor:
            cursor.execute(
                "UPDATE Ratings SET movie_id = %s, user_id = %s, rating_value = %s WHERE rating_id = %s",
                (rating["movie_id"], rating["user_id"], rating["rating_value"], rating_id)
            )
            rows_affected = cursor.rowcount
        return rows_affected

    def delete(self, rating_id):
        with db_cursor() as cursor:
            cursor.execute("DELETE FROM Ratings WHERE rating_id = %s", (rating_id,))
            rows_affected = cursor.rowcount
        return rows_affected

    def get_by_movie(self, movie_id):
        """М:1 - Вивести фільм з вложеним масивом рейтингів"""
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

    def get_by_user(self, user_id):
        """М:1 - Вивести користувача з вложеним масивом рейтингів"""
        with db_cursor(dictionary=True) as cursor:
            cursor.execute("""
                SELECT u.user_id, u.username,
                       r.rating_id, r.rating_value, r.rating_date, 
                       m.movie_id, m.title, m.release_year
                FROM Users u
                LEFT JOIN Ratings r ON u.user_id = r.user_id
                LEFT JOIN Movies m ON r.movie_id = m.movie_id
                WHERE u.user_id = %s
                ORDER BY r.rating_date DESC
            """, (user_id,))
            rows = cursor.fetchall()

        if not rows:
            return None

        # Формуємо структурований результат
        user_data = {
            "user_id": rows[0]["user_id"],
            "username": rows[0]["username"],
            "ratings": []
        }

        # Додаємо всі рейтинги у вложений масив
        for row in rows:
            if row["rating_id"]:  # Перевіряємо, чи є рейтинг
                rating = {
                    "rating_id": row["rating_id"],
                    "rating_value": row["rating_value"],
                    "rating_date": row["rating_date"],
                    "movie_id": row["movie_id"],
                    "movie_title": row["title"],
                    "release_year": row["release_year"]
                }
                user_data["ratings"].append(rating)

        return user_data
