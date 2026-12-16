from config.db_config import db_cursor


class UserDAO:
    def get_all(self):
        with db_cursor(dictionary=True) as cursor:
            cursor.execute("SELECT * FROM Users")
            data = cursor.fetchall()
        return data

    def get_by_id(self, user_id):
        with db_cursor(dictionary=True) as cursor:
            cursor.execute("SELECT * FROM Users WHERE user_id = %s", (user_id,))
            data = cursor.fetchone()
        return data

    def create(self, user):
        with db_cursor() as cursor:
            cursor.execute(
                "INSERT INTO Users (username, email) VALUES (%s, %s)",
                (user["username"], user["email"])
            )
            user_id = cursor.lastrowid
        return user_id

    def update(self, user_id, user):
        with db_cursor() as cursor:
            cursor.execute(
                "UPDATE Users SET username = %s, email = %s WHERE user_id = %s",
                (user["username"], user["email"], user_id)
            )
            rows_affected = cursor.rowcount
        return rows_affected

    def delete(self, user_id):
        with db_cursor() as cursor:
            cursor.execute("DELETE FROM Users WHERE user_id = %s", (user_id,))
            rows_affected = cursor.rowcount
        return rows_affected

    def get_user_ratings(self, user_id):
        """M:1 - Вивести користувача з вложеним масивом рейтингів"""
        with db_cursor(dictionary=True) as cursor:
            cursor.execute("""
                SELECT u.user_id, u.username, u.email,
                       r.rating_id, r.rating_value, r.rating_date,
                       m.movie_id, m.title
                FROM Users u
                LEFT JOIN Ratings r ON u.user_id = r.user_id
                LEFT JOIN Movies m ON r.movie_id = m.movie_id
                WHERE u.user_id = %s
            """, (user_id,))
            rows = cursor.fetchall()

        if not rows:
            return None

        # Формуємо структурований результат
        user_data = {
            "user_id": rows[0]["user_id"],
            "username": rows[0]["username"],
            "email": rows[0]["email"],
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
                    "movie_title": row["title"]
                }
                user_data["ratings"].append(rating)

        return user_data

    def get_user_reviews(self, user_id):
        """M:1 - Вивести користувача з вложеним масивом відгуків"""
        with db_cursor(dictionary=True) as cursor:
            cursor.execute("""
                SELECT u.user_id, u.username, u.email,
                       r.review_id, r.review_text, r.review_date,
                       m.movie_id, m.title
                FROM Users u
                LEFT JOIN Reviews r ON u.user_id = r.user_id
                LEFT JOIN Movies m ON r.movie_id = m.movie_id
                WHERE u.user_id = %s
            """, (user_id,))
            rows = cursor.fetchall()

        if not rows:
            return None

        # Формуємо структурований результат
        user_data = {
            "user_id": rows[0]["user_id"],
            "username": rows[0]["username"],
            "email": rows[0]["email"],
            "reviews": []
        }

        # Додаємо всі відгуки у вложений масив
        for row in rows:
            if row["review_id"]:  # Перевіряємо, чи є відгук
                review = {
                    "review_id": row["review_id"],
                    "review_text": row["review_text"],
                    "review_date": row["review_date"],
                    "movie_id": row["movie_id"],
                    "movie_title": row["title"]
                }
                user_data["reviews"].append(review)

        return user_data
